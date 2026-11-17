from PIL import Image

from conftest import FIXTURES, encode, sample_image
from settings import get_settings


def upload(client, data, name="photo.jpg"):
    return client.post("/api/predict", files={"file": (name, data)})


def test_health_reports_classes_scores_and_slider_start(client):
    body = client.get("/api/health").json()
    assert body["status"] == "ok" and len(body["classes"]) == 7
    assert body["default_confidence"] == 0.25 and body["min_confidence"] == 0.05
    assert body["scores"]["test_mAP50-95"] == 0.383


def test_settings_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("ONNX_THREADS", "3")
    monkeypatch.setenv("DEFAULT_CONFIDENCE", "0.4")
    get_settings.cache_clear()
    try:
        settings = get_settings()
        assert settings.onnx_threads == 3 and settings.default_confidence == 0.4
    finally:
        get_settings.cache_clear()


def test_photo_returns_its_size_and_boxes_inside_it(client):
    photos = sorted(FIXTURES.glob("*.jpg"))
    data = photos[0].read_bytes() if photos else encode(sample_image(1280, 720))
    response = upload(client, data)
    assert response.status_code == 200
    body = response.json()
    for d in body["detections"]:
        x1, y1, x2, y2 = d["box"]
        assert 0 <= x1 <= x2 <= body["width"] and 0 <= y1 <= y2 <= body["height"]
        assert d["confidence"] >= get_settings().min_confidence
        assert d["label"] in client.get("/api/health").json()["classes"]


def test_unreadable_file_returns_400(client):
    assert upload(client, b"this is not an image").status_code == 400


def test_gif_returns_400(client):
    assert upload(client, encode(sample_image(), "GIF"), "photo.gif").status_code == 400


def test_bomb_returns_400(client):
    assert upload(client, encode(Image.new("RGB", (8000, 8000)), "PNG"), "bomb.png").status_code == 400


def test_upload_over_the_limit_returns_413(client):
    assert upload(client, b"0" * (get_settings().max_upload_mb * 1024 * 1024 + 1)).status_code == 413
