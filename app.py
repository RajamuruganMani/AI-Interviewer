import streamlit as st

from components.auth_page import render as render_auth
from components.landing_page import render as render_landing
from components.styles import inject_global_styles


st.set_page_config(
    page_title="AI Mock Interviewer",
    page_icon="AI",
    layout="wide",
)

inject_global_styles()
if st.session_state.get("auth_page"):
    render_auth()
else:
    render_landing()
