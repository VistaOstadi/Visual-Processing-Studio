"""Small pieces shared by several panels."""

import streamlit as st

from config import ASSETS_DIR


def load_css():
    css = (ASSETS_DIR / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def render_header():
    st.markdown(
        """
        <div class="app-header">
            <h1 class="brand-name">
                Image Processing <span class="brand-accent">Studio</span>
            </h1>
        </div>
        """,
        unsafe_allow_html=True
    )


def panel_header(eyebrow, title, badge=None):
    badge_html = f'<span class="count-badge">{badge}</span>' if badge is not None else ""

    st.markdown(
        f"""
        <div class="panel-header-row">
            <div class="panel-header">
                <div class="panel-eyebrow">{eyebrow}</div>
                <div class="panel-title">{title}</div>
            </div>
            {badge_html}
        </div>
        """,
        unsafe_allow_html=True
    )


def toggle_with_slider(label, key, slider_label, slider_key, **slider_args):
    """A checkbox that reveals a slider when it is checked."""
    enabled = st.checkbox(label, key=key)

    if enabled:
        st.slider(slider_label, key=slider_key, **slider_args)

    return enabled


def format_bytes(size):
    for unit in ("B", "KB", "MB"):
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"
