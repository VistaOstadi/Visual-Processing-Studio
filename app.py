"""Image Processing Studio - entry point.

Only wiring lives here: page setup, the order things run in on every rerun,
and the four-column layout. Everything else is in state.py, cache.py,
core/ (logic) and ui/ (one module per panel).
"""

import streamlit as st

import state
from cache import load_preview_source, process_preview
from core.pipeline import build_steps
from ui.common import load_css, render_header
from ui.navigation import render_navigation
from ui.pipeline_panel import render_pipeline
from ui.preview import render_preview
from ui.settings import render_settings
from ui.upload import render_upload_screen

st.set_page_config(
    page_title="Image Processing Studio",
    layout="wide"
)

load_css()
state.init_state()
state.update_pipeline_state()
render_header()

if st.session_state.uploaded_image is None:
    render_upload_screen()

else:
    image_id = st.session_state.image_id
    steps = build_steps(st.session_state.pipeline_order, st.session_state)

    source = load_preview_source(image_id, st.session_state.uploaded_image)
    processed = process_preview(image_id, steps, source) if steps else source

    navigation, settings, preview, pipeline = st.columns(
        [0.55, 1.4, 3.8, 1.5],
        gap="small"
    )

    with navigation:
        render_navigation()

    with settings:
        render_settings()

    with preview:
        render_preview(source, processed)

    with pipeline:
        render_pipeline(steps, source, processed)
