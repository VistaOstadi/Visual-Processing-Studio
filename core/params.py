"""Default value of every control.

The same keys are used in three places at once: as Streamlit widget keys,
as parameter names inside every operation, and in the Undo/Redo snapshots.
"""

PARAM_DEFAULTS = {
    # Transform
    "horizontal_flip": False,
    "vertical_flip": False,
    "rotation_angle": 0,
    "resize_enabled": False,
    "resize_scale": 100,
    # Color & Tone
    "grayscale": False,
    "brightness": 0,
    "contrast": 100,
    "saturation": 100,
    "sepia": False,
    # Blur
    "gaussian_blur": False,
    "gaussian_kernel": 5,
    "average_blur": False,
    "average_kernel": 5,
    "median_blur": False,
    "median_kernel": 5,
    "bilateral_blur": False,
    "bilateral_diameter": 5,
    # Noise & Denoising
    "add_noise": False,
    "noise_amount": 25,
    "noise_type": "Gaussian",
    "reduce_noise": False,
    "denoising_strength": 5,
    # Sharpening
    "sharpening": False,
    "sharpening_amount": 3,
    "sharpening_method": "Unsharp Mask",
    # Advanced
    "edge_detection": False,
    "edge_method": "Canny",
    "edge_threshold": 100,
    "emboss": False,
    "threshold": False,
    "threshold_value": 127,
}


OUTPUT_DEFAULTS = {
    "output_format": "PNG",
    "output_quality": 100,
}
