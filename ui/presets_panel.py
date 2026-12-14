"""Presets tab: ready-made looks."""

import streamlit as st

from core.operations import OPERATIONS_BY_ID
from core.presets import PRESETS
from state import apply_preset, apply_random_preset


def render_presets():
    st.caption("A preset replaces your current adjustments. You can fine-tune it in Adjust afterwards.")

    st.button(
        "Surprise me",
        key="surprise_button",
        icon=":material/casino:",
        use_container_width=True,
        on_click=apply_random_preset
    )

    for preset in PRESETS:
        chain = " → ".join(
            OPERATIONS_BY_ID[op_id].title for op_id, _ in preset.steps
        )

        with st.container(
            horizontal=True,
            gap="small",
            vertical_alignment="center",
            key=f"preset_{preset.id}"
        ):
            st.markdown(f":material/{preset.icon}:")

            st.markdown(
                f"""
                <div class="preset-text">
                    <div class="preset-title">{preset.title}</div>
                    <div class="preset-detail">{chain}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.button(
                "",
                key=f"apply_{preset.id}",
                icon=":material/arrow_forward:",
                type="tertiary",
                help=f"Apply {preset.title}",
                on_click=apply_preset,
                args=(preset.id,)
            )
