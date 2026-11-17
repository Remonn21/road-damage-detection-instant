import json
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from PIL import Image

from detector import Detector
from image_io import UnreadableImage, read_image
from schemas import HealthResponse, PredictResponse
from settings import get_settings

HERE = Path(__file__).parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    card = json.loads((HERE / settings.model_card_path).read_text())
    detector = Detector(HERE / settings.model_path, card["classes"], card["image_size"], settings.onnx_threads)
    detector.detect(Image.new("RGB", (card["image_size"], card["image_size"])), settings.min_confidence)
    app.state.card = card
    app.state.detector = detector
    yield


app = FastAPI(title="Road Damage Detector", lifespan=lifespan)


@app.get("/api/health", response_model=HealthResponse)
def health():
    settings = get_settings()
    card = app.state.card
    return HealthResponse(
        status="ok",
        model=card["model"],
        classes=card["classes"],
        default_confidence=settings.default_confidence,
        min_confidence=settings.min_confidence,
        scores=card["scores"],
    )


@app.post("/api/predict", response_model=PredictResponse)
def predict(file: UploadFile):
    settings = get_settings()
    limit = settings.max_upload_mb * 1024 * 1024
    # shortcut: the body is already parsed by now, add a proxy limit when I host it publicly
    data = file.file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(413, f"Image is larger than {settings.max_upload_mb} MB.")
    try:
        image = read_image(data)
    except UnreadableImage:
        raise HTTPException(400, "Could not read this file. Upload a JPEG, PNG, WebP or BMP image.")

    start = time.perf_counter()
    detections = app.state.detector.detect(image, settings.min_confidence)
    return PredictResponse(
        width=image.width,
        height=image.height,
        inference_ms=round((time.perf_counter() - start) * 1000, 1),
        detections=detections,
    )


# last so it can't shadow /api. no static folder in dev, Vite serves the page
static_dir = HERE / get_settings().static_dir
if static_dir.is_dir():
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
