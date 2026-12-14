"""Ready-made combinations of operations."""

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Preset:
    id: str
    title: str
    icon: str                 # Material icon name
    steps: tuple              # ((operation id, {parameter: value}), ...)


PRESETS = [
    Preset("vintage", "Vintage Film", "filter_vintage", (
        ("sepia", {"sepia": True}),
        ("contrast", {"contrast": 115}),
        ("add_noise", {"add_noise": True, "noise_amount": 12,
                       "noise_type": "Gaussian"}),
    )),

    Preset("bw_drama", "Black & White Drama", "filter_b_and_w", (
        ("grayscale", {"grayscale": True}),
        ("contrast", {"contrast": 150}),
        ("sharpening", {"sharpening": True, "sharpening_amount": 4,
                        "sharpening_method": "Unsharp Mask"}),
    )),

    Preset("soft_portrait", "Soft Portrait", "face", (
        ("bilateral_blur", {"bilateral_blur": True, "bilateral_diameter": 9}),
        ("brightness", {"brightness": 10}),
        ("saturation", {"saturation": 110}),
    )),

    Preset("clean_sharp", "Clean & Sharp", "auto_fix_high", (
        ("reduce_noise", {"reduce_noise": True, "denoising_strength": 4}),
        ("sharpening", {"sharpening": True, "sharpening_amount": 4,
                        "sharpening_method": "Unsharp Mask"}),
    )),

    Preset("vivid", "Vivid Pop", "wb_sunny", (
        ("saturation", {"saturation": 140}),
        ("contrast", {"contrast": 115}),
        ("sharpening", {"sharpening": True, "sharpening_amount": 3,
                        "sharpening_method": "Unsharp Mask"}),
    )),

    Preset("sketch", "Edge Sketch", "draw", (
        ("gaussian_blur", {"gaussian_blur": True, "gaussian_kernel": 3}),
        ("edge_detection", {"edge_detection": True, "edge_method": "Canny",
                            "edge_threshold": 60}),
    )),

    Preset("relief", "Relief", "layers", (
        ("emboss", {"emboss": True}),
        ("contrast", {"contrast": 120}),
    )),
]


PRESETS_BY_ID = {preset.id: preset for preset in PRESETS}


def random_steps():
    """A random combination of 3-4 effects for the "Surprise me" button."""
    rng = random.Random()

    options = {
        "sepia": lambda: {"sepia": True},
        "grayscale": lambda: {"grayscale": True},
        "brightness": lambda: {"brightness": rng.choice([-30, -20, 20, 30])},
        "contrast": lambda: {"contrast": rng.choice([70, 80, 130, 150])},
        "saturation": lambda: {"saturation": rng.choice([50, 70, 140, 170])},
        "gaussian_blur": lambda: {"gaussian_blur": True,
                                  "gaussian_kernel": rng.choice([3, 5, 7, 9])},
        "sharpening": lambda: {"sharpening": True,
                               "sharpening_amount": rng.randint(2, 6),
                               "sharpening_method": rng.choice(
                                   ["Unsharp Mask", "Laplacian"])},
        "add_noise": lambda: {"add_noise": True,
                              "noise_amount": rng.choice([10, 15, 20]),
                              "noise_type": rng.choice(
                                  ["Gaussian", "Salt & Pepper"])},
        "flip_h": lambda: {"horizontal_flip": True},
        "rotate": lambda: {"rotation_angle": rng.choice([-20, -10, 10, 20, 90])},
    }

    chosen = rng.sample(list(options), rng.randint(3, 4))
    return tuple((op_id, options[op_id]()) for op_id in chosen)
