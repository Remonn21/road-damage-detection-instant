from dataclasses import dataclass
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image

from schemas import Detection

PAD_GREY = 114


@dataclass(frozen=True)
class Letterbox:
    scale: float
    pad_x: int
    pad_y: int


def resize_linear(pixels: np.ndarray, width: int, height: int) -> np.ndarray:
    # copies cv2 INTER_LINEAR, which Ultralytics trains and predicts with. Pillow's bilinear
    # blurs big photos while shrinking them and halved one pothole's confidence (0.47 -> 0.23)
    in_height, in_width = pixels.shape[:2]
    xs = np.clip((np.arange(width) + 0.5) * in_width / width - 0.5, 0, in_width - 1)
    ys = np.clip((np.arange(height) + 0.5) * in_height / height - 0.5, 0, in_height - 1)
    x0, y0 = xs.astype(int), ys.astype(int)
    x1, y1 = np.minimum(x0 + 1, in_width - 1), np.minimum(y0 + 1, in_height - 1)
    fx, fy = (xs - x0).astype(np.float32)[None, :, None], (ys - y0).astype(np.float32)[:, None, None]
    top_rows, bottom_rows = pixels[y0], pixels[y1]
    top = top_rows[:, x0] * (1 - fx) + top_rows[:, x1] * fx
    bottom = bottom_rows[:, x0] * (1 - fx) + bottom_rows[:, x1] * fx
    return np.rint(top * (1 - fy) + bottom * fy).astype(np.uint8)


def letterbox(image: Image.Image, size: int) -> tuple[np.ndarray, Letterbox]:
    width, height = image.size
    scale = min(size / width, size / height)
    new_width, new_height = round(width * scale), round(height * scale)
    # same rounding as Ultralytics' LetterBox, so boxes land on the same pixels
    pad_x = round((size - new_width) / 2 - 0.1)
    pad_y = round((size - new_height) / 2 - 0.1)
    canvas = np.full((size, size, 3), PAD_GREY, dtype=np.uint8)
    canvas[pad_y : pad_y + new_height, pad_x : pad_x + new_width] = resize_linear(np.asarray(image), new_width, new_height)
    tensor = canvas.astype(np.float32).transpose(2, 0, 1)[None] / 255.0
    return tensor, Letterbox(scale, pad_x, pad_y)


def to_original(boxes: np.ndarray, letter: Letterbox, width: int, height: int) -> np.ndarray:
    original = boxes.astype(np.float64)
    original[:, [0, 2]] = ((original[:, [0, 2]] - letter.pad_x) / letter.scale).clip(0, width)
    original[:, [1, 3]] = ((original[:, [1, 3]] - letter.pad_y) / letter.scale).clip(0, height)
    return original


class Detector:
    def __init__(self, model_path: Path, class_names: list[str], image_size: int, threads: int):
        options = ort.SessionOptions()
        # 6 threads ran about twice as fast as the default on my laptop, the slow cores held it back
        options.intra_op_num_threads = threads
        self.session = ort.InferenceSession(str(model_path), options, providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name
        self.class_names = class_names
        self.image_size = image_size

    def detect(self, image: Image.Image, min_confidence: float) -> list[Detection]:
        tensor, letter = letterbox(image, self.image_size)
        # NMS is inside the file (exported with nms=True), so up to 300 rows of x1 y1 x2 y2 confidence class
        rows = self.session.run(None, {self.input_name: tensor})[0][0]
        rows = rows[rows[:, 4] >= min_confidence]
        boxes = to_original(rows[:, :4], letter, *image.size)
        return [
            Detection(label=self.class_names[int(row[5])], confidence=round(float(row[4]), 4), box=tuple(round(float(v), 1) for v in box))
            for row, box in zip(rows, boxes)
        ]
