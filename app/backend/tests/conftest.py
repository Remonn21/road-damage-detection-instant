import io
import os
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

BACKEND = Path(__file__).parent.parent
FIXTURES = Path(__file__).parent / "fixtures"
sys.path.insert(0, str(BACKEND))

# tests use the committed example values, so my local .env can't change the results
for line in (BACKEND / ".env.example").read_text().splitlines():
    if line.strip() and not line.startswith("#"):
        key, value = line.split("=", 1)
        os.environ[key] = value


def sample_image(width=300, height=200):
    # gradient so a wrong rotation changes the pixels
    x, y = np.meshgrid(np.linspace(0, 255, width), np.linspace(0, 255, height))
    return Image.fromarray(np.dstack([x, y, 255 - x]).astype(np.uint8))


def encode(image, fmt="JPEG", **options):
    buffer = io.BytesIO()
    if fmt == "JPEG":
        options.setdefault("quality", 95)
    image.save(buffer, fmt, **options)
    return buffer.getvalue()


@pytest.fixture(scope="session")
def client():
    from fastapi.testclient import TestClient

    from main import app

    with TestClient(app) as test_client:
        yield test_client
