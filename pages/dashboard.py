from html import escape

import streamlit as st

from components.styles import inject_global_styles
from views.results import render as render_score, render_evaluating
from views.setup import render as render_setup
from views.text_interview import render as render_text
from views.video_interview import render as render_video, render_complete as render_video_complete
from utils.session import reset_interview_state


st.set_page_config(
    page_title="Interview Dashboard · AI Interviewer",
    page_icon="AI",
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_global_styles()

if "screen" not in st.session_state:
    st.session_state.screen = "setup"

if not st.session_state.get("auth_user") and not st.session_state.get("demo_access"):
    st.session_state.auth_page = True
    st.switch_page("app.py")
    st.stop()

user = st.session_state.get("auth_user")
with st.container(key="dashboard_nav"):
    if user:
        nav_brand, nav_user, nav_home, nav_exit = st.columns([5, 3, 1, 1])
    else:
        nav_brand, nav_user, nav_home = st.columns([5, 3, 1])
    with nav_brand:
        st.markdown(
            """
            <div class="dashboard-brand">
              <span class="dashboard-brand-mark" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M5 6.75A2.75 2.75 0 0 1 7.75 4h8.5A2.75 2.75 0 0 1 19 6.75v5.5A2.75 2.75 0 0 1 16.25 15H11l-4.5 4v-4.25A2.75 2.75 0 0 1 5 12.5z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>
                  <path d="M9 9.5h6m-6 3h4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>
                </svg>
              </span>
              <span>AI Interviewer</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with nav_user:
        if user:
            display_name = str(user.get("name", "Candidate"))
            initials = "".join(part[0] for part in display_name.split()[:2]).upper() or "C"
            st.markdown(
                f'<div class="dashboard-account"><span class="dashboard-account-avatar">{escape(initials)}</span>'
                f'<span><strong>{escape(display_name)}</strong><small>Signed in</small></span></div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="dashboard-account"><span class="dashboard-account-avatar">D</span>'
                '<span><strong>Demo workspace</strong><small>No account required</small></span></div>',
                unsafe_allow_html=True,
            )
    with nav_home:
        if st.button("Home", key="dashboard_home", use_container_width=True):
            st.session_state.pop("demo_access", None)
            st.switch_page("app.py")
    if user:
        with nav_exit:
            if st.button("Log out", key="dashboard_logout", use_container_width=True):
                reset_interview_state(st.session_state)
                st.session_state.pop("auth_user", None)
                st.session_state.pop("demo_access", None)
                st.session_state.auth_page = True
                st.session_state.auth_mode = "login"
                st.switch_page("app.py")

screen = st.session_state.screen
if screen == "setup":
    render_setup()
elif screen == "text":
    render_text()
elif screen == "video":
    render_video()
elif screen == "video_complete":
    render_video_complete()
elif screen == "evaluating":
    render_evaluating()
elif screen == "score":
    render_score()
else:
    st.session_state.screen = "setup"
    render_setup()
