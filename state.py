"""Session state: defaults, callbacks and the Undo/Redo history.

app.py calls init_state() and update_pipeline_state() at the top of every
run, because the setup has to happen again on every rerun. The other
functions are callbacks: Streamlit runs them when a button is clicked,
BEFORE the script reruns.
"""

import hashlib

import streamlit as st

from config import HISTORY_LIMIT, ZOOM_MAX, ZOOM_MIN, ZOOM_STEP
from core.imaging import image_dimensions
from core.operations import OPERATIONS_BY_ID
from core.params import OUTPUT_DEFAULTS, PARAM_DEFAULTS
from core.pipeline import sync_order
from core.presets import PRESETS_BY_ID, random_steps


# region Setup

def default_state():
    """A fresh dict on every call, so the lists are never shared between sessions."""
    return {
        "uploaded_image": None,   # bytes of the uploaded file
        "image_name": "",
        "image_size": (0, 0),
        "image_id": "",           # md5 of the bytes: the cache key of the image
        "active_section": "Adjust",
        "zoom_level": 100,
        "final": None,            # last full-resolution export
        "pipeline_order": [],     # operation ids, in the order they were applied
        "history": [],            # snapshots for undo / redo
        "history_index": -1,      # which snapshot is "now"
    }


def init_state():
    """Create every session key that does not exist yet. Runs on every rerun."""
    for key, value in default_state().items():
        st.session_state.setdefault(key, value)

    for key, value in {**PARAM_DEFAULTS, **OUTPUT_DEFAULTS}.items():
        st.session_state.setdefault(key, value)
        st.session_state[key] = st.session_state[key]


def update_pipeline_state():
    """Work out which operations are active, keep the order they were applied
    in, and record history. Runs on every rerun, before anything is drawn."""
    st.session_state.pipeline_order = sync_order(
        st.session_state.pipeline_order,
        st.session_state
    )
    record_history()

# endregion


# region Callbacks: image

def save_uploaded_image():
    """Store everything we need from the uploader.

    """
    uploaded_file = st.session_state.image_uploader

    if uploaded_file is not None:
        data = uploaded_file.getvalue()
        st.session_state.uploaded_image = data
        st.session_state.image_name = uploaded_file.name
        st.session_state.image_size = image_dimensions(data)
        st.session_state.image_id = hashlib.md5(data).hexdigest()
        st.session_state.zoom_level = 100
        st.session_state.final = None


def replace_image():
    st.session_state.uploaded_image = None


def change_section(section):
    st.session_state.active_section = section


def zoom_in():
    st.session_state.zoom_level = min(
        ZOOM_MAX, st.session_state.zoom_level + ZOOM_STEP
    )


def zoom_out():
    st.session_state.zoom_level = max(
        ZOOM_MIN, st.session_state.zoom_level - ZOOM_STEP
    )

# endregion


# region Callbacks: reset / remove

def remove_operation(op_id):
    """Switch an operation off by putting its controls back to default."""
    for key in OPERATIONS_BY_ID[op_id].keys:
        st.session_state[key] = PARAM_DEFAULTS[key]


def reset_all():
    for key, value in PARAM_DEFAULTS.items():
        st.session_state[key] = value
    st.session_state.pipeline_order = []


def reset_workspace():
    """Clear the pipeline, output settings, zoom and the last export."""
    reset_all()

    for key, value in OUTPUT_DEFAULTS.items():
        st.session_state[key] = value

    st.session_state.zoom_level = 100
    st.session_state.final = None

# endregion


# region Presets

def apply_steps(steps):
    """Replace the current adjustments with a list of (operation, params)."""
    reset_all()

    order = []
    for op_id, params in steps:
        for key, value in params.items():
            st.session_state[key] = value
        order.append(op_id)

    st.session_state.pipeline_order = order


def apply_preset(preset_id):
    apply_steps(PRESETS_BY_ID[preset_id].steps)


def apply_random_preset():
    apply_steps(random_steps())

# endregion


# region Undo / Redo

def record_history():
    """Save a snapshot whenever the controls changed since the last one."""
    snapshot = {
        "params": {key: st.session_state[key] for key in PARAM_DEFAULTS},
        "order": list(st.session_state.pipeline_order),
    }

    history = st.session_state.history
    index = st.session_state.history_index

    if not history:
        history.append(snapshot)
        index = 0

    elif snapshot != history[index]:
        del history[index + 1:]          # a new change erases the "redo" future
        history.append(snapshot)
        index = len(history) - 1

        if len(history) > HISTORY_LIMIT:
            history.pop(0)
            index -= 1

    st.session_state.history_index = index


def restore_snapshot(index):
    snapshot = st.session_state.history[index]

    for key, value in snapshot["params"].items():
        st.session_state[key] = value

    st.session_state.pipeline_order = list(snapshot["order"])
    st.session_state.history_index = index


def undo():
    if st.session_state.history_index > 0:
        restore_snapshot(st.session_state.history_index - 1)


def redo():
    if st.session_state.history_index < len(st.session_state.history) - 1:
        restore_snapshot(st.session_state.history_index + 1)

# endregion
