from pathlib import Path

import streamlit as st


STYLE_DIR = Path(__file__).resolve().parent.parent / "assets" / "css"


def inject_global_styles() -> None:
    css = (STYLE_DIR / "app.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
