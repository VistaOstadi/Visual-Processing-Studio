"""Fourth column: the list of applied operations and the export settings."""

from pathlib import Path

import streamlit as st

from cache import estimate_encoded_size
from core.imaging import decode_image, encode_image
from core.operations import OPERATIONS_BY_ID
from core.pipeline import run_pipeline
from state import remove_operation, reset_all, reset_workspace
from ui.common import format_bytes, panel_header


def render_steps():
    order = st.session_state.pipeline_order

    if not order:
        st.info("No operations applied yet.")
        return

    for position, op_id in enumerate(order, start=1):
        operation = OPERATIONS_BY_ID[op_id]

        with st.container(
            horizontal=True,
            gap="small",
            vertical_alignment="center",
            key=f"step_{op_id}"
        ):
            st.markdown(
                f'<div class="step-index">{position}</div>',
                unsafe_allow_html=True
            )

            st.markdown(f":material/{operation.icon}:")

            st.markdown(
                f"""
                <div class="step-text">
                    <div class="step-title">{operation.title}</div>
                    <div class="step-detail">{operation.detail(st.session_state)}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.button(
                "",
                key=f"remove_{op_id}",
                icon=":material/close:",
                type="tertiary",
                help="Remove",
                on_click=remove_operation,
                args=(op_id,)
            )


def render_pipeline(steps, source, processed):
    with st.container(key="pipeline_panel"):

        panel_header(
            "OUTPUT", "Processing Pipeline",
            badge=len(st.session_state.pipeline_order)
        )

        label_column, clear_column = st.columns([2, 1], vertical_alignment="center")

        with label_column:
            st.caption("Selected Operations")

        with clear_column:
            st.button(
                "Clear",
                key="clear_button",
                type="tertiary",
                on_click=reset_all,
                disabled=not st.session_state.pipeline_order
            )

        with st.container(key="steps_scroll"):
            render_steps()

        # region Output settings

        fmt = st.session_state.output_format
        quality = st.session_state.output_quality
        image_id = st.session_state.image_id

        # Preview -> full resolution factor, used for the estimates
        full_width, full_height = st.session_state.image_size
        factor = full_width / source.shape[1]

        out_height, out_width = processed.shape[:2]
        estimated_size = (
            estimate_encoded_size(image_id, steps, fmt, quality, processed)
            * factor * factor
        )

        with st.container(border=True, key="output_box"):
            st.markdown("**Output settings**")

            st.selectbox(
                "Format",
                options=["PNG", "JPEG", "WEBP"],
                key="output_format"
            )

            st.slider(
                "Quality",
                min_value=1, max_value=100, step=1, format="%d%%",
                key="output_quality",
                disabled=(fmt == "PNG"),
                help="Quality applies to JPEG and WEBP. PNG is lossless."
            )

            st.markdown(
                f"""
                <div class="output-row">
                    <span>Output size</span>
                    <span>{round(out_width * factor)} × {round(out_height * factor)}</span>
                </div>
                <div class="output-row">
                    <span>Estimated size</span>
                    <span>~ {format_bytes(estimated_size)}</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        # endregion

        # region Actions

        signature = (image_id, steps, fmt, quality)

        if st.button(
            "Process image",
            key="process_button",
            icon=":material/play_arrow:",
            type="primary",
            use_container_width=True
        ):
            with st.spinner("Processing full resolution..."):
                full_image = decode_image(st.session_state.uploaded_image)
                result = run_pipeline(full_image, steps)
                data, mime = encode_image(result, fmt, quality)

            extension = "jpg" if fmt == "JPEG" else fmt.lower()
            stem = Path(st.session_state.image_name).stem

            st.session_state.final = {
                "signature": signature,
                "data": data,
                "mime": mime,
                "file_name": f"{stem}_processed.{extension}",
            }

        final = st.session_state.final
        is_ready = final is not None and final["signature"] == signature

        reset_column, download_column = st.columns(2, gap="small")

        with reset_column:
            st.button(
                "Reset",
                key="reset_button",
                icon=":material/restart_alt:",
                use_container_width=True,
                on_click=reset_workspace
            )

        with download_column:
            st.download_button(
                "Download",
                data=final["data"] if is_ready else b"",
                file_name=final["file_name"] if is_ready else "image.png",
                mime=final["mime"] if is_ready else "image/png",
                key="download_button",
                icon=":material/download:",
                disabled=not is_ready,
                use_container_width=True
            )

        if final is None:
            status, text = "idle", "Ready to process"
        elif is_ready:
            status, text = "done", f"Processed · {format_bytes(len(final['data']))}"
        else:
            status, text = "stale", "Settings changed · process again"

        st.markdown(
            f'<div class="status-line {status}"><span class="status-dot"></span>{text}</div>',
            unsafe_allow_html=True
        )
