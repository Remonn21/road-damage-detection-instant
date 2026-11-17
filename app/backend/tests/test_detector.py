import json

import numpy as np
import pytest
from PIL import Image

from conftest import BACKEND, FIXTURES
from detector import PAD_GREY, Detector, Letterbox, letterbox, to_original
from image_io import read_image

CLASSES = ["alligator", "block", "crack", "edge", "longitudinal", "pothole", "transverse"]


def test_wide_photo_is_shrunk_and_padded_top_and_bottom():
    tensor, letter = letterbox(Image.new("RGB", (1280, 720), (200, 10, 10)), 640)
    assert tensor.shape == (1, 3, 640, 640) and tensor.dtype == np.float32
    assert letter == Letterbox(scale=0.5, pad_x=0, pad_y=140)
    assert np.allclose(tensor[0, :, 0, 0], PAD_GREY / 255)
    assert np.allclose(tensor[0, :, 320, 320], np.array([200, 10, 10]) / 255)


def test_box_mapped_in_and_back_is_unchanged():
    letter = Letterbox(scale=0.5, pad_x=0, pad_y=140)
    box = np.array([[100.0, 50.0, 300.0, 250.0]])
    in_model = box * 0.5 + np.array([0, 140, 0, 140])
    assert np.allclose(to_original(in_model, letter, 1280, 720), box)


def test_boxes_are_clipped_inside_the_photo():
    clipped = to_original(np.array([[-20.0, 100.0, 700.0, 600.0]]), Letterbox(0.5, 0, 140), 1280, 720)
    assert clipped.tolist() == [[0.0, 0.0, 1280.0, 720.0]]


def iou(a, b):
    x1, y1, x2, y2 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


EXPECTED = FIXTURES / "expected_boxes.json"


@pytest.mark.skipif(not EXPECTED.exists(), reason="run tests/make_expected_boxes.py on real test photos first")
def test_same_boxes_as_ultralytics_on_real_photos():
    detector = Detector(BACKEND / "model" / "road_damage_yolo26s.onnx", CLASSES, 640, 6)
    for photo, expected in json.loads(EXPECTED.read_text()).items():
        ours = detector.detect(read_image((FIXTURES / photo).read_bytes()), 0.05)
        # my resize copies cv2's but rounds a pixel off by 1 sometimes, hence the tolerances
        for want in expected:
            same_class = [d for d in ours if d.label == want["label"]]
            assert same_class, f"{photo}: no {want['label']} box"
            best = max(same_class, key=lambda d: iou(d.box, want["box"]))
            assert iou(best.box, want["box"]) >= 0.9, (photo, want, best)
            assert abs(best.confidence - want["confidence"]) <= 0.03, (photo, want, best)
        assert abs(sum(d.confidence >= 0.25 for d in ours) - len(expected)) <= 1, photo
