"""Left column: the section buttons."""

import streamlit as st

from config import SECTIONS
from state import change_section


def render_navigation():
    with st.container(key="nav_panel"):

        for name, icon in SECTIONS.items():
            is_active = st.session_state.active_section == name

            st.button(
                name,
                key=f"nav_{name.lower()}",
                icon=icon,
                type="primary" if is_active else "secondary",
                use_container_width=True,
                on_click=change_section,
                args=(name,)
            )
