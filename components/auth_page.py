from pathlib import Path

import streamlit as st

from components.landing_page import open_dashboard
from services.auth_service import AuthError, AuthService
from utils.session import reset_interview_state


AUTH_CSS = Path(__file__).resolve().parent.parent / "assets" / "css" / "auth.css"


def _show_login(auth: AuthService) -> None:
    st.markdown("### Welcome back")
    st.markdown('<p class="auth-subtitle">Log in to continue your interview preparation.</p>', unsafe_allow_html=True)
    with st.form("login_form"):
        email = st.text_input("Email address", key="login_email", placeholder="you@example.com", max_chars=254)
        password = st.text_input("Password", type="password", key="login_password", max_chars=128)
        submitted = st.form_submit_button("Log in", type="primary", use_container_width=True)

    if submitted:
        account = auth.authenticate(email, password)
        if account is None:
            st.error("The email or password is incorrect.")
        else:
            reset_interview_state(st.session_state)
            st.session_state.auth_user = account
            st.session_state.pop("demo_access", None)
            open_dashboard()

    st.markdown('<div class="auth-switch-prompt">New to AI Interviewer?</div>', unsafe_allow_html=True)
    if st.button("Create an account", key="show_signup"):
        st.session_state.auth_mode = "signup"
        st.rerun()


def _show_signup(auth: AuthService) -> None:
    st.markdown("### Create your account")
    st.markdown('<p class="auth-subtitle">Start practising with a free personal account.</p>', unsafe_allow_html=True)
    with st.form("signup_form"):
        name = st.text_input("Full name", key="signup_name", placeholder="Your name", max_chars=100)
        email = st.text_input("Email address", key="signup_email", placeholder="you@example.com", max_chars=254)
        password = st.text_input("Password", type="password", key="signup_password", help="Use 8 to 128 characters.", max_chars=128)
        confirm_password = st.text_input("Confirm password", type="password", key="signup_confirm_password", max_chars=128)
        submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)

    if submitted:
        if password != confirm_password:
            st.error("The passwords do not match.")
        else:
            try:
                auth.create_account(name, email, password)
            except AuthError as exc:
                st.error(str(exc))
            else:
                reset_interview_state(st.session_state)
                st.session_state.auth_user = {
                    "email": auth.normalize_email(email),
                    "name": name.strip(),
                }
                st.session_state.pop("demo_access", None)
                open_dashboard()

    st.markdown('<div class="auth-switch-prompt">Already have an account?</div>', unsafe_allow_html=True)
    if st.button("Log in", key="show_login"):
        st.session_state.auth_mode = "login"
        st.rerun()


def render() -> None:
    css = AUTH_CSS.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    auth = AuthService()

    with st.container(key="auth_page"):
        st.markdown(
            """
            <div class="auth-brand">
              <span class="auth-logo" aria-hidden="true">AI</span>
              <span>AI Interviewer</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("← Back to home", key="auth_back_home"):
            st.session_state.auth_page = False
            st.session_state.auth_mode = "login"
            st.rerun()

        left, right = st.columns([1, 1], gap="large")
        with left:
            st.markdown(
                """
                <section class="auth-intro">
                  <div class="auth-eyebrow">YOUR NEXT OPPORTUNITY STARTS HERE</div>
                  <h1>Show up ready.<br><span>Go further.</span></h1>
                  <p>Practise realistic interviews, build confidence, and get clear feedback tailored to your goals.</p>
                  <div class="auth-points">
                    <div><span>✓</span>Personalised interview practice</div>
                    <div><span>✓</span>Text and video interview modes</div>
                    <div><span>✓</span>Actionable, AI-powered feedback</div>
                  </div>
                </section>
                """,
                unsafe_allow_html=True,
            )
        with right:
            with st.container(key="auth_card"):
                mode = st.session_state.get("auth_mode", "login")
                if mode == "signup":
                    _show_signup(auth)
                else:
                    _show_login(auth)

                st.markdown('<div class="auth-divider"><span>OR</span></div>', unsafe_allow_html=True)
                if st.button("Try Demo — no account needed", key="auth_try_demo"):
                    reset_interview_state(st.session_state)
                    st.session_state.pop("auth_user", None)
                    st.session_state.demo_access = True
                    open_dashboard()
