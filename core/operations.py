"""Every effect, plus the registry that describes how the UI uses it.

Each effect is a small function (image, params) -> image. The registry at
the bottom adds a title, an icon and the rules the interface needs.
"""

from dataclasses import dataclass
from typing import Callable

import cv2
import numpy as np


def _clip(array):
    return np.clip(array, 0, 255).astype(np.uint8)


def _gray_to_rgb(gray):
    return cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)


def _to_gray(img):
    return cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)


def _rotate_fit(img, p):
    """Rotate and expand the canvas so nothing is cut off."""
    height, width = img.shape[:2]
    center = (width / 2, height / 2)

    matrix = cv2.getRotationMatrix2D(center, p["rotation_angle"], 1.0)

    cos = abs(matrix[0, 0])
    sin = abs(matrix[0, 1])
    new_width = int(height * sin + width * cos)
    new_height = int(height * cos + width * sin)

    matrix[0, 2] += new_width / 2 - center[0]
    matrix[1, 2] += new_height / 2 - center[1]

    return cv2.warpAffine(img, matrix, (new_width, new_height))


def _resize(img, p):
    scale = p["resize_scale"] / 100
    height, width = img.shape[:2]
    size = (max(1, int(width * scale)), max(1, int(height * scale)))
    method = cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC
    return cv2.resize(img, size, interpolation=method)


def _grayscale(img, p):
    return _gray_to_rgb(_to_gray(img))


def _brightness(img, p):
    return _clip(img.astype(np.int16) + p["brightness"])


def _contrast(img, p):
    factor = p["contrast"] / 100
    return _clip((img.astype(np.float32) - 128) * factor + 128)


def _saturation(img, p):
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * p["saturation"] / 100, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)


def _sepia(img, p):
    matrix = np.array([
        [0.393, 0.769, 0.189],
        [0.349, 0.686, 0.168],
        [0.272, 0.534, 0.131],
    ], dtype=np.float32)
    return _clip(cv2.transform(img.astype(np.float32), matrix))


def _gaussian_blur(img, p):
    k = p["gaussian_kernel"]
    return cv2.GaussianBlur(img, (k, k), 0)


def _average_blur(img, p):
    k = p["average_kernel"]
    return cv2.blur(img, (k, k))


def _median_blur(img, p):
    return cv2.medianBlur(img, p["median_kernel"])


def _bilateral(img, p):
    return cv2.bilateralFilter(img, p["bilateral_diameter"], 75, 75)


def _add_noise(img, p):
    rng = np.random.default_rng(42)   # fixed seed: stable preview
    amount = p["noise_amount"]

    if p["noise_type"] == "Gaussian":
        noise = rng.normal(0, amount * 0.8, img.shape)
        return _clip(img.astype(np.float32) + noise)

    # Salt & Pepper
    result = img.copy()
    probability = amount / 100 * 0.15
    mask = rng.random(img.shape[:2])
    result[mask < probability / 2] = 0
    result[mask > 1 - probability / 2] = 255
    return result


def _reduce_noise(img, p):
    s = p["denoising_strength"]
    return cv2.fastNlMeansDenoisingColored(img, None, s, s, 7, 21)


def _sharpen(img, p):
    amount = p["sharpening_amount"]

    if p["sharpening_method"] == "Unsharp Mask":
        blurred = cv2.GaussianBlur(img, (0, 0), 1.5)
        k = amount * 0.35
        return cv2.addWeighted(img, 1 + k, blurred, -k, 0)

    # Laplacian
    kernel = np.array([[0, -1, 0], [-1, 4, -1], [0, -1, 0]], dtype=np.float32)
    laplacian = cv2.filter2D(img.astype(np.float32), -1, kernel)
    return _clip(img.astype(np.float32) + laplacian * amount * 0.25)


def _edges(img, p):
    gray = _to_gray(img)
    threshold = max(1, p["edge_threshold"])

    if p["edge_method"] == "Canny":
        edges = cv2.Canny(gray, threshold, threshold * 2)
    else:
        gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0)
        gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1)
        magnitude = cv2.convertScaleAbs(cv2.magnitude(gx, gy))
        _, edges = cv2.threshold(magnitude, threshold, 255, cv2.THRESH_TOZERO)

    return _gray_to_rgb(edges)


def _emboss(img, p):
    kernel = np.array([[-2, -1, 0], [-1, 1, 1], [0, 1, 2]], dtype=np.float32)
    relief = cv2.filter2D(_to_gray(img).astype(np.float32), -1, kernel) + 128
    return _gray_to_rgb(_clip(relief))


def _threshold(img, p):
    _, binary = cv2.threshold(_to_gray(img), p["threshold_value"], 255, cv2.THRESH_BINARY)
    return _gray_to_rgb(binary)


@dataclass(frozen=True)
class Operation:
    id: str
    title: str
    icon: str                       # Material icon name
    keys: tuple                     # parameters this operation owns
    is_active: Callable             # (params) -> bool
    detail: Callable                # (params) -> short text for the pipeline
    apply: Callable                 # (image, params) -> image


OPERATIONS = [
    # Transform
    Operation("flip_h", "Horizontal Flip", "flip",
              ("horizontal_flip",),
              lambda p: p["horizontal_flip"],
              lambda p: "Mirror left to right",
              lambda img, p: cv2.flip(img, 1)),

    Operation("flip_v", "Vertical Flip", "flip",
              ("vertical_flip",),
              lambda p: p["vertical_flip"],
              lambda p: "Mirror top to bottom",
              lambda img, p: cv2.flip(img, 0)),

    Operation("rotate", "Rotate", "rotate_right",
              ("rotation_angle",),
              lambda p: p["rotation_angle"] != 0,
              lambda p: f"Angle {p['rotation_angle']}°",
              _rotate_fit),

    Operation("resize", "Resize", "aspect_ratio",
              ("resize_enabled", "resize_scale"),
              lambda p: p["resize_enabled"],
              lambda p: f"Scale {p['resize_scale']}%",
              _resize),

    # Color & Tone
    Operation("grayscale", "Grayscale", "filter_b_and_w",
              ("grayscale",),
              lambda p: p["grayscale"],
              lambda p: "Remove color",
              _grayscale),

    Operation("brightness", "Brightness", "brightness_6",
              ("brightness",),
              lambda p: p["brightness"] != 0,
              lambda p: f"{p['brightness']:+d}",
              _brightness),

    Operation("contrast", "Contrast", "contrast",
              ("contrast",),
              lambda p: p["contrast"] != 100,
              lambda p: f"{p['contrast']}%",
              _contrast),

    Operation("saturation", "Saturation", "palette",
              ("saturation",),
              lambda p: p["saturation"] != 100,
              lambda p: f"{p['saturation']}%",
              _saturation),

    Operation("sepia", "Sepia", "filter_vintage",
              ("sepia",),
              lambda p: p["sepia"],
              lambda p: "Warm vintage tone",
              _sepia),

    # Blur
    Operation("gaussian_blur", "Gaussian Blur", "blur_on",
              ("gaussian_blur", "gaussian_kernel"),
              lambda p: p["gaussian_blur"],
              lambda p: f"Kernel {p['gaussian_kernel']} × {p['gaussian_kernel']}",
              _gaussian_blur),

    Operation("average_blur", "Average Blur", "blur_on",
              ("average_blur", "average_kernel"),
              lambda p: p["average_blur"],
              lambda p: f"Kernel {p['average_kernel']} × {p['average_kernel']}",
              _average_blur),

    Operation("median_blur", "Median Blur", "blur_on",
              ("median_blur", "median_kernel"),
              lambda p: p["median_blur"],
              lambda p: f"Kernel {p['median_kernel']} × {p['median_kernel']}",
              _median_blur),

    Operation("bilateral_blur", "Bilateral Filter", "blur_on",
              ("bilateral_blur", "bilateral_diameter"),
              lambda p: p["bilateral_blur"],
              lambda p: f"Diameter {p['bilateral_diameter']} px",
              _bilateral),

    # Noise & Denoising
    Operation("add_noise", "Add Noise", "grain",
              ("add_noise", "noise_amount", "noise_type"),
              lambda p: p["add_noise"],
              lambda p: f"{p['noise_type']} · Amount {p['noise_amount']}",
              _add_noise),

    Operation("reduce_noise", "Reduce Noise", "auto_fix_high",
              ("reduce_noise", "denoising_strength"),
              lambda p: p["reduce_noise"],
              lambda p: f"Strength {p['denoising_strength']}",
              _reduce_noise),

    # Sharpening
    Operation("sharpening", "Sharpen", "deblur",
              ("sharpening", "sharpening_amount", "sharpening_method"),
              lambda p: p["sharpening"],
              lambda p: f"{p['sharpening_method']} · Amount {p['sharpening_amount']}",
              _sharpen),

    # Advanced
    Operation("edge_detection", "Edge Detection", "border_style",
              ("edge_detection", "edge_method", "edge_threshold"),
              lambda p: p["edge_detection"],
              lambda p: f"{p['edge_method']} · Threshold {p['edge_threshold']}",
              _edges),

    Operation("emboss", "Emboss", "layers",
              ("emboss",),
              lambda p: p["emboss"],
              lambda p: "Relief effect",
              _emboss),

    Operation("threshold", "Threshold", "tonality",
              ("threshold", "threshold_value"),
              lambda p: p["threshold"],
              lambda p: f"Value {p['threshold_value']}",
              _threshold),
]


OPERATIONS_BY_ID = {operation.id: operation for operation in OPERATIONS}
