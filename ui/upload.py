"""The first screen: choose an image."""

import streamlit as st

from state import save_uploaded_image


def render_upload_screen():
    st.markdown(
        """
        <div class="hero-section">
            <h1 class="hero-title">
                Transform. Enhance. <span>Refine.</span>
            </h1>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.file_uploader(
        "Upload an image",
        type=["png", "jpg", "jpeg", "bmp", "webp"],
        label_visibility="collapsed",
        key="image_uploader",
        on_change=save_uploaded_image
    )

    st.markdown(
        """
        <p class="upload-caption">
            SUPPORTED FORMATS: PNG, JPG, JPEG, BMP, WEBP
        </p>
        """,
        unsafe_allow_html=True
    )
