import streamlit as st

from models.schemas import (
    VIDEO_INTERVIEW_DURATION_MINUTES,
    InterviewConfig,
    InterviewSession,
)
from services.groq_service import GroqService
from services.avatar_service import AvatarService
from utils.session import new_session_id


def rerun():
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()


def render():
    st.header("Choose interview mode")
    mode = st.radio("Interview mode", ["text", "video"], format_func=lambda x: x.title())
    difficulty = st.selectbox("Difficulty", ["beginner", "intermediate", "advanced"], index=1)
    question_count = st.slider("Number of questions", 1, 20, 8)
    st.info("A clarification may be asked once per question. Clarifications do not add scored questions.")

    if mode == "video":
        st.warning("Microphone permission is required. Camera is optional. You may switch to text if media fails.")
    if st.button("Start interview", type="primary", use_container_width=True):
        config = InterviewConfig(
            mode=mode,
            difficulty=difficulty,
            language="English",
            question_count=question_count,
            duration_limit=(
                VIDEO_INTERVIEW_DURATION_MINUTES if mode == "video" else 20
            ),
            optional_job_description=st.session_state.get("job_description", ""),
        )
        groq = GroqService()
        profile = st.session_state.profile
        try:
            with st.spinner("Creating your question plan..."):
                questions = groq.plan_interview(profile, config, config.optional_job_description)
        except Exception as exc:
            st.error(f"Question planning failed: {type(exc).__name__}. Please retry.")
            return
        session = InterviewSession(
            session_id=new_session_id(),
            profile=profile,
            config=config,
            questions=questions,
            state="Interviewing",
        )
        st.session_state.config = config
        st.session_state.interview = session
        st.session_state.screen = "text" if mode == "text" else "video"
        rerun()
