import streamlit as st
from models.schemas import CandidateProfile


def rerun():
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()


def render():
    st.header("Resume review")
    profile = st.session_state.profile
    st.caption("Correct any extracted profile fields before starting.")

    skills = st.text_area("Skills (one per line)", "\n".join(profile.skills), height=150)
    experience = st.text_area("Experience (one per line)", "\n".join(profile.experience), height=150)
    education = st.text_area("Education (one per line)", "\n".join(profile.education), height=100)
    projects = st.text_area("Projects (one per line)", "\n".join(profile.projects), height=150)
    summary = st.text_area("Summary", profile.summary, height=100)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Re-upload", use_container_width=True):
            st.session_state.screen = "setup"
            rerun()
    with col2:
        if st.button("Continue", type="primary", use_container_width=True):
            profile.skills = [item.strip() for item in skills.splitlines() if item.strip()]
            profile.experience = [item.strip() for item in experience.splitlines() if item.strip()]
            profile.education = [item.strip() for item in education.splitlines() if item.strip()]
            profile.projects = [item.strip() for item in projects.splitlines() if item.strip()]
            profile.summary = summary
            st.session_state.profile = profile
            st.session_state.screen = "mode"
            rerun()
