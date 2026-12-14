"""Second column: the controls of the active tab."""

import streamlit as st

from state import redo, undo
from ui.common import panel_header, toggle_with_slider
from ui.presets_panel import render_presets


def render_adjust_controls():

    # region Transform

    with st.expander("Transform", expanded=True):

        st.checkbox("Horizontal Flip", key="horizontal_flip")
        st.checkbox("Vertical Flip", key="vertical_flip")

        st.slider(
            "Rotation Angle",
            min_value=-180,
            max_value=180,
            step=1,
            key="rotation_angle"
        )

        toggle_with_slider(
            "Enable Resize", "resize_enabled", "Scale", "resize_scale",
            min_value=10, max_value=200, step=5, format="%d%%"
        )

    # endregion

    # region Color & Tone

    with st.expander("Color & Tone"):

        st.checkbox("Grayscale", key="grayscale")

        st.slider(
            "Brightness",
            min_value=-100, max_value=100, step=1,
            key="brightness"
        )

        st.slider(
            "Contrast",
            min_value=0, max_value=200, step=5, format="%d%%",
            key="contrast"
        )

        st.slider(
            "Saturation",
            min_value=0, max_value=200, step=5, format="%d%%",
            key="saturation"
        )

        st.checkbox("Sepia", key="sepia")

    # endregion

    # region Blur

    with st.expander("Blur"):

        kernel = dict(min_value=1, max_value=31, step=2)

        toggle_with_slider(
            "Gaussian Blur", "gaussian_blur",
            "Gaussian Kernel", "gaussian_kernel", **kernel
        )
        toggle_with_slider(
            "Average Blur", "average_blur",
            "Average Kernel", "average_kernel", **kernel
        )
        toggle_with_slider(
            "Median Blur", "median_blur",
            "Median Kernel", "median_kernel", **kernel
        )
        toggle_with_slider(
            "Bilateral Filter", "bilateral_blur",
            "Filter Diameter", "bilateral_diameter",
            min_value=1, max_value=15, step=2
        )

    # endregion

    # region Noise & Denoising

    with st.expander("Noise & Denoising"):

        if st.checkbox("Add Noise", key="add_noise"):
            st.slider(
                "Noise Amount",
                min_value=1, max_value=100, step=1,
                key="noise_amount"
            )
            st.selectbox(
                "Noise Type",
                options=["Gaussian", "Salt & Pepper"],
                key="noise_type"
            )

        toggle_with_slider(
            "Reduce Noise", "reduce_noise",
            "Denoising Strength", "denoising_strength",
            min_value=1, max_value=10, step=1
        )

    # endregion

    # region Sharpening

    with st.expander("Sharpening"):

        if st.checkbox("Enable Sharpening", key="sharpening"):
            st.slider(
                "Sharpening Amount",
                min_value=1, max_value=10, step=1,
                key="sharpening_amount"
            )
            st.selectbox(
                "Sharpening Method",
                options=["Unsharp Mask", "Laplacian"],
                key="sharpening_method"
            )

    # endregion

    # region Advanced

    with st.expander("Advanced"):

        if st.checkbox("Edge Detection", key="edge_detection"):
            st.selectbox(
                "Edge Detection Method",
                options=["Canny", "Sobel"],
                key="edge_method"
            )
            st.slider(
                "Edge Threshold",
                min_value=0, max_value=255, step=5,
                key="edge_threshold"
            )

        st.checkbox("Emboss", key="emboss")

        toggle_with_slider(
            "Threshold", "threshold", "Threshold Value", "threshold_value",
            min_value=0, max_value=255, step=1
        )


def render_settings():
    with st.container(key="settings_panel"):

        section = st.session_state.active_section

        # Detect is built in a later step
        if section == "Detect":
            panel_header("DETECT", "Coming next")
            st.markdown('<div class="panel-divider"></div>', unsafe_allow_html=True)
            st.info("Object detection will be added in a later step.")
            return

        is_presets = section == "Presets"

        # Header + Undo / Redo

        header_column, undo_column, redo_column = st.columns(
            [5, 0.6, 0.6],
            gap="small",
            vertical_alignment="center"
        )

        with header_column:
            if is_presets:
                panel_header("PRESETS", "Quick Looks")
            else:
                panel_header("ADJUSTMENTS", "Processing Controls")

        with undo_column:
            st.button(
                "",
                key="undo_button",
                icon=":material/undo:",
                help="Undo",
                on_click=undo,
                disabled=st.session_state.history_index <= 0
            )

        with redo_column:
            st.button(
                "",
                key="redo_button",
                icon=":material/redo:",
                help="Redo",
                on_click=redo,
                disabled=(
                    st.session_state.history_index
                    >= len(st.session_state.history) - 1
                )
            )

        st.markdown('<div class="panel-divider"></div>', unsafe_allow_html=True)

        if is_presets:
            render_presets()
        else:
            render_adjust_controls()
