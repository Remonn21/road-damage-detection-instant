import json
from pathlib import Path

from ultralytics import YOLO

# run once by hand after putting real test photos in fixtures/, it needs Ultralytics, the app doesn't
FIXTURES = Path(__file__).parent / "fixtures"
model = YOLO(str(Path(__file__).parent.parent / "model" / "road_damage_yolo26s.onnx"), task="detect")
expected = {}
for photo in sorted(FIXTURES.glob("*.jpg")):
    result = model.predict(str(photo), conf=0.25, imgsz=640, verbose=False)[0]
    expected[photo.name] = [
        {"label": model.names[int(c)], "confidence": round(float(s), 4), "box": [round(float(v), 1) for v in box]}
        for box, c, s in zip(result.boxes.xyxy.tolist(), result.boxes.cls.tolist(), result.boxes.conf.tolist())
    ]
(FIXTURES / "expected_boxes.json").write_text(json.dumps(expected, indent=1))
print({name: len(boxes) for name, boxes in expected.items()})
