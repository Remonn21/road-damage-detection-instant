import io

from PIL import Image, ImageOps

# blocks decompression bombs, Pillow errors at 2x this
Image.MAX_IMAGE_PIXELS = 25_000_000
ALLOWED_FORMATS = ("JPEG", "PNG", "WEBP", "BMP")


class UnreadableImage(ValueError):
    pass


def read_image(data: bytes) -> Image.Image:
    try:
        with Image.open(io.BytesIO(data), formats=ALLOWED_FORMATS) as image:
            # phone photos come rotated and only EXIF says so
            return ImageOps.exif_transpose(image).convert("RGB")
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        raise UnreadableImage(str(error)) from error
