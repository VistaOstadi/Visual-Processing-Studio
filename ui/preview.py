"""Third column: toolbar, before/after canvas and the zoom controls."""

import base64

import streamlit as st
import streamlit.components.v1 as components

from config import ASSETS_DIR, CANVAS_HEIGHT
from core.imaging import encode_image
from state import replace_image, zoom_in, zoom_out


def read_canvas_template():
    """The before/after slider is plain HTML + JavaScript kept in assets/canvas.html."""
    return (ASSETS_DIR / "canvas.html").read_text(encoding="utf-8")


def to_data_uri(data, mime="image/jpeg"):
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def show_html(html, height):
    """Newer Streamlit versions replaced components.html with st.iframe."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        components.html(html, height=height)


def render_canvas(compare, source, processed):
    before = encode_image(source, "JPEG", 90)[0]
    after = encode_image(processed, "JPEG", 90)[0] if processed is not source else before

    height, width = processed.shape[:2]

    # Resize is shown at its real scale: 50% looks half as big, 200% twice.
    display_scale = (
        st.session_state.resize_scale / 100
        if st.session_state.resize_enabled else 1.0
    )

    # Real output size (the preview is a downscaled copy)
    factor = st.session_state.image_size[0] / source.shape[1]
    dims_text = f"{round(width * factor)} × {round(height * factor)} px"

    html = (
        read_canvas_template()
        .replace("__RATIO__", f"{width} / {height}")
        .replace("__ZOOM__", str(st.session_state.zoom_level / 100 * display_scale))
        .replace("__MODE__", "compare" if compare else "preview")
        .replace("__DIMS__", dims_text)
        .replace("__BEFORE__", to_data_uri(before))
        .replace("__AFTER__", to_data_uri(after))
    )

    show_html(html, CANVAS_HEIGHT)


def render_preview(source, processed):
    image_name = st.session_state.image_name
    image_width, image_height = st.session_state.image_size

    # region Toolbar: file info (left) + zoom (right)

    with st.container(
        horizontal=True,
        gap="medium",
        vertical_alignment="center",
        key="preview_toolbar"
    ):

        with st.container(
            horizontal=True,
            gap="small",
            vertical_alignment="center",
            width="stretch",
            key="file_info"
        ):
            st.markdown(":material/image:")

            st.markdown(
                f"""
                <div class="toolbar-file">
                    <div class="toolbar-file-name">{image_name}</div>
                    <div class="toolbar-file-size">
                        {image_width} × {image_height}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with st.container(
            horizontal=True,
            gap="small",
            vertical_alignment="center",
            width=140,
            key="zoom_box"
        ):
            st.button(
                "",
                key="zoom_out",
                icon=":material/zoom_out:",
                type="tertiary",
                help="Zoom out",
                on_click=zoom_out
            )

            st.markdown(
                f'<div class="zoom-value">{st.session_state.zoom_level}%</div>',
                unsafe_allow_html=True
            )

            st.button(
                "",
                key="zoom_in",
                icon=":material/zoom_in:",
                type="tertiary",
                help="Zoom in",
                on_click=zoom_in
            )

    # endregion

    # region Canvas: mode switch floats at the top center

    with st.container(key="canvas"):

        MODE_LABELS = {
            "Compare": ":material/view_column: Compare",
            "Preview": ":material/image: Preview",
        }

        with st.container(width=230, key="mode_box"):
            st.segmented_control(
                "Preview Mode",
                options=list(MODE_LABELS),
                format_func=MODE_LABELS.get,
                default="Preview",
                key="preview_mode",
                label_visibility="collapsed",
                width="stretch"
            )

        # The control returns None if the active option is clicked again
        mode = st.session_state.preview_mode or "Preview"

        render_canvas(mode == "Compare", source, processed)

    # endregion

    st.button(
        "Replace image",
        key="replace_image",
        icon=":material/upload:",
        on_click=replace_image
    )
