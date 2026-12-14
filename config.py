"""Constants used in more than one place."""

from pathlib import Path

ASSETS_DIR = Path(__file__).parent / "assets"

SECTIONS = {
    "Adjust": ":material/tune:",
    "Presets": ":material/auto_awesome:",
    "Detect": ":material/center_focus_strong:",
}

CANVAS_HEIGHT = 640
PREVIEW_MAX_SIDE = 1200
HISTORY_LIMIT = 50

ZOOM_MIN = 10
ZOOM_MAX = 200
ZOOM_STEP = 10
