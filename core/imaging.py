"""Reading, resizing and saving images (no effects here)."""

import io

import cv2
import numpy as np
from PIL import Image, ImageOps


def decode_image(data):
    """Bytes -> RGB uint8 array (EXIF orientation applied)."""
    image = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
    return np.array(image.convert("RGB"))


def image_dimensions(data):
    """(width, height) of the image as it will be processed."""
    image = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
    return image.size


def limit_size(img, max_side):
    """Downscale so the longest side is at most max_side."""
    height, width = img.shape[:2]
    scale = max_side / max(height, width)

    if scale >= 1:
        return img

    return cv2.resize(
        img,
        (int(width * scale), int(height * scale)),
        interpolation=cv2.INTER_AREA
    )


def encode_image(img, fmt="PNG", quality=100):
    """RGB array -> (bytes, mime). Quality applies to JPEG and WEBP."""
    fmt = fmt.upper()
    buffer = io.BytesIO()
    pil_image = Image.fromarray(img)

    if fmt == "JPEG":
        pil_image.save(buffer, "JPEG", quality=quality)
        mime = "image/jpeg"
    elif fmt == "WEBP":
        pil_image.save(buffer, "WEBP", quality=quality)
        mime = "image/webp"
    else:
        pil_image.save(buffer, "PNG")
        mime = "image/png"

    return buffer.getvalue(), mime
