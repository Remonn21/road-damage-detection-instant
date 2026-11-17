# Road Damage Detector

Upload a road photo and the app draws a box around each piece of damage it finds, labelled with the damage type and the model's confidence. A slider sets the lowest confidence a box needs to be shown.

The model is YOLO26s, trained on the [Road Damage dataset](https://universe.roboflow.com/trafficsignssafeway/road-damage-l1ju7) by TrafficSignsSafeway on Roboflow: 6,757 photos with 7 damage types (alligator, block, crack, edge, longitudinal, pothole, transverse). On the 681 test photos it scored mAP50-95 0.383. At the 25% setting it found about half of the damage (recall 0.51), and 62% of its boxes were correct. It rarely finds `edge`, which had only 10 training photos. All training and test results are in `../results/`.

## How it works

```
Browser (React page, draws the boxes)
    |  POST /api/predict
    v
FastAPI + ONNX Runtime + YOLO26s   (one Docker container, port 8000)
```

The server turns the photo upright using its EXIF data, shrinks it to fit 640 × 640 without stretching, and pads the rest with grey, the same way the training images were prepared. The model returns up to 300 boxes, and the server maps them back to the photo's own pixels. Photos stay in memory and are never saved.

The ONNX file includes the step that removes duplicate boxes (NMS), with the same settings used to score the model: confidence 0.001 and overlap 0.7. Because every photo is padded to a full 640 × 640 square, the app scores a little lower than the reported results, which pad each photo only to its own shape: test mAP50-95 0.348 against 0.383.

## Settings

All settings are in `backend/.env`. Copy `backend/.env.example` to `backend/.env` to start.

| Setting | Example | Meaning |
|---|---|---|
| `MODEL_PATH` | `model/road_damage_yolo26s.onnx` | The ONNX model |
| `MODEL_CARD_PATH` | `model/model_card.json` | Class names, input size and test scores |
| `ONNX_THREADS` | `6` | CPU threads. On a 16-thread laptop, 6 threads ran about twice as fast as the default |
| `MIN_CONFIDENCE` | `0.05` | The lowest confidence the server returns |
| `DEFAULT_CONFIDENCE` | `0.25` | The slider's starting value |
| `MAX_UPLOAD_MB` | `10` | The largest photo accepted |
| `STATIC_DIR` | `static` | The built page's folder inside Docker |

`frontend/.env` has one setting, `VITE_API_TARGET`, which `npm run dev` uses to reach the backend.

## Run with Docker

From this folder:

```bash
docker build -t road-damage-app .
```

```bash
docker run --rm --env-file backend/.env -p 8000:8000 road-damage-app
```

Then open http://localhost:8000.

The image is 510 MB on disk (141 MB compressed). On a 16-thread laptop the model takes 90 to 145 ms per photo inside the container, and a full request for a 3680 × 2760 photo, including upload and decoding, takes about 0.25 s.

## Develop without Docker

```bash
cd backend && pip install -r requirements-dev.txt && python -m pytest && uvicorn main:app --reload
```

In a second terminal:

```bash
cd frontend && npm ci && npm run dev
```

## API

`POST /api/predict` takes a multipart `file` field and returns:

```json
{
  "width": 1280,
  "height": 720,
  "inference_ms": 121.3,
  "detections": [{ "label": "pothole", "confidence": 0.82, "box": [412.0, 380.5, 655.2, 470.1] }]
}
```

`box` is x1, y1, x2, y2 in the photo's own pixels. The server returns `400` for an unreadable or unsupported file and `413` for a file above `MAX_UPLOAD_MB`. `GET /api/health` returns the model name, its classes, the slider settings and the test scores.

## Tests

Run `python -m pytest` in `backend/`. The tests cover photo reading (formats, EXIF rotation, broken files and decompression bombs), the letterbox maths, the API and its errors, and settings from the environment. One more test compares the app's boxes with Ultralytics' on real test photos. To enable it, put the photos in `tests/fixtures/` and run `tests/make_expected_boxes.py` once. That script needs Ultralytics, but the app does not.

## Credits

Dataset: [Road Damage](https://universe.roboflow.com/trafficsignssafeway/road-damage-l1ju7) by TrafficSignsSafeway, CC BY 4.0. Model: YOLO26s by Ultralytics (AGPL-3.0).
