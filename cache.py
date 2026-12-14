"""Cached wrappers around the processing code.

Arguments that start with an underscore are not hashed by Streamlit, so the
image arrays are passed that way and a cheap id/steps pair is the cache key.
"""

import streamlit as st

from config import PREVIEW_MAX_SIDE
from core.imaging import decode_image, encode_image, limit_size
from core.pipeline import run_pipeline


@st.cache_data(show_spinner=False, max_entries=4)
def load_preview_source(image_id, _data):
    """Downscaled RGB copy of the upload. Used for the live preview."""
    return limit_size(decode_image(_data), PREVIEW_MAX_SIDE)


@st.cache_data(show_spinner=False, max_entries=48)
def process_preview(image_id, steps, _source):
    """Run the pipeline on the preview image. Cached per pipeline."""
    return run_pipeline(_source, steps)


@st.cache_data(show_spinner=False, max_entries=48)
def estimate_encoded_size(image_id, steps, fmt, quality, _array):
    return len(encode_image(_array, fmt, quality)[0])
