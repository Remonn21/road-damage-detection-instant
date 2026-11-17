import numpy as np
import pytest
from PIL import Image

from conftest import encode, sample_image
from image_io import UnreadableImage, read_image


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP", "BMP"])
def test_allowed_formats_read_as_rgb(fmt):
    image = read_image(encode(sample_image(), fmt))
    assert image.mode == "RGB" and image.size == (300, 200)


def test_exif_rotated_photo_comes_out_upright():
    upright = sample_image()
    exif = Image.Exif()
    exif[274] = 6  # 6 = rotate 90 clockwise, what phones write
    rotated = read_image(encode(upright.transpose(Image.Transpose.ROTATE_90), exif=exif))
    assert rotated.size == upright.size
    difference = np.abs(np.asarray(rotated, dtype=float) - np.asarray(read_image(encode(upright)), dtype=float))
    assert difference.mean() < 3


@pytest.mark.parametrize("data", [b"", b"this is not an image", encode(sample_image())[:200]])
def test_unreadable_bytes_are_rejected(data):
    with pytest.raises(UnreadableImage):
        read_image(data)


def test_gif_is_rejected():
    with pytest.raises(UnreadableImage):
        read_image(encode(sample_image(), "GIF"))


def test_decompression_bomb_is_rejected():
    # tiny file, 64 megapixels when decoded
    with pytest.raises(UnreadableImage):
        read_image(encode(Image.new("RGB", (8000, 8000)), "PNG"))
