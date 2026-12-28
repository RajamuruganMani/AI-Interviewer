import time

import streamlit as st

from components.sofia import message as sofia_message, typing_indicator
from models.schemas import (
    VIDEO_INTERVIEW_DURATION_MINUTES,
    InterviewConfig,
    InterviewSession,
)
from services.groq_service import GroqService
from services.resume_parser import ResumeParseError, extract_text
from utils.session import new_session_id
from utils.validation import validate_name, validate_role


ROLES = [
    "Python Developer", "Java Developer", "Full Stack Developer",
    "Salesforce Developer", "Data Analyst", "Data Scientist",
    "AI/ML Engineer", "DevOps Engineer", "Software Engineer",
    "Business Analyst", "Other",
]
SETUP_PROMPTS = {
    "name": "To get started, what name should I use for your interview?",
    "role": "Thanks, {name}. What role are you preparing to interview for?",
    "resume": "Great choice. Upload your resume so I can tailor the interview to your experience.",
    "mode": "Your resume is ready. Would you prefer a text interview or a video interview?",
}


def rerun():
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()


def _render_sofia_prompt(prompt: str, animate: bool) -> None:
    if not animate:
        st.markdown(sofia_message(prompt), unsafe_allow_html=True)
        return

    prompt_slot = st.empty()
    prompt_slot.markdown(typing_indicator(), unsafe_allow_html=True)
    time.sleep(1.2)
    prompt_slot.markdown(sofia_message(prompt), unsafe_allow_html=True)


def _start_interview(name: str, role: str, resume, mode: str) -> None:
    try:
        validated_name = validate_name(name)
        validated_role = validate_role(role)
        if not resume:
            st.error("Please upload your resume.")
            return

        with st.spinner("Sofia is preparing your interview..."):
            resume_text = extract_text(resume)
            groq = GroqService()
            profile = groq.analyse_resume(resume_text, validated_name, validated_role)
            config = InterviewConfig(
                mode=mode,
                duration_limit=(
                    VIDEO_INTERVIEW_DURATION_MINUTES if mode == "video" else 20
                ),
            )
            questions = groq.plan_interview(profile, config)

        st.session_state.profile = profile
        st.session_state.config = config
        st.session_state.interview = InterviewSession(
            session_id=new_session_id(),
            profile=profile,
            config=config,
            questions=questions,
            state="Interviewing",
        )
        st.session_state.evaluations = []
        st.session_state.screen = "text" if mode == "text" else "video"
        rerun()
    except ResumeParseError as exc:
        st.error(str(exc))
    except ValueError as exc:
        st.error(str(exc))
    except Exception as exc:
        st.error(
            f"Interview could not be started ({type(exc).__name__}): {exc}. "
            "Please retry."
        )


def render():
    step = st.session_state.setdefault("setup_step", "name")
    if step not in SETUP_PROMPTS:
        step = "name"
        st.session_state.setup_step = step

    name = st.session_state.get("setup_candidate_name", "")
    role_choice = st.session_state.get("setup_target_role", ROLES[0])
    role = (
        st.session_state.get("setup_custom_role", "")
        if role_choice == "Other"
        else role_choice
    )
    resume = st.session_state.get("setup_resume")

    with st.container(key="setup_panel"):
        st.markdown(
            '<div class="dashboard-eyebrow">YOUR PERSONAL INTERVIEW SESSION</div>',
            unsafe_allow_html=True,
        )
        st.title("Let's get your interview ready")
        st.caption("Sofia will guide you through a few quick steps.")

        with st.container(key="setup_chat_history"):
            if step == "name":
                st.markdown(
                    sofia_message(
                        "Hi, I'm Sofia. I'll help you set up a personalised mock interview."
                    ),
                    unsafe_allow_html=True,
                )

            prompt = SETUP_PROMPTS[step].format(name=name)
            typing_step = st.session_state.get("setup_typing_step")
            animate_prompt = typing_step == step
            if animate_prompt:
                st.session_state.pop("setup_typing_step", None)
            _render_sofia_prompt(prompt, animate_prompt)

        if step == "name":
            with st.container(key="setup_composer"):
                with st.form("setup_name_form", enter_to_submit=True, border=False):
                    answer_column, send_column = st.columns([1, 0.18], gap="small")
                    with answer_column:
                        answer = st.text_input(
                            "Your name",
                            key="setup_name_draft",
                            placeholder="Type your name...",
                            label_visibility="collapsed",
                            max_chars=100,
                        )
                    with send_column:
                        send_name = st.form_submit_button(
                            "Send",
                            type="primary",
                            use_container_width=True,
                        )
            if send_name:
                try:
                    st.session_state.setup_candidate_name = validate_name(answer)
                except ValueError as exc:
                    st.error(str(exc))
                else:
                    st.session_state.setup_step = "role"
                    st.session_state.setup_typing_step = "role"
                    rerun()
        elif step == "role":
            role_choice = st.selectbox(
                "Target role",
                ROLES,
                index=ROLES.index(role_choice),
                key="setup_role_choice",
            )
            if role_choice == "Other":
                custom_role = st.text_input(
                    "Your target role",
                    key="setup_custom_role_draft",
                    placeholder="e.g. Product Manager",
                )
            else:
                custom_role = role_choice

            if st.button("Continue", key="setup_role_continue", type="primary"):
                try:
                    validate_role(custom_role)
                except ValueError as exc:
                    st.error(str(exc))
                else:
                    st.session_state.setup_target_role = role_choice
                    st.session_state.setup_custom_role = (
                        custom_role if role_choice == "Other" else ""
                    )
                    st.session_state.setup_step = "resume"
                    st.session_state.setup_typing_step = "resume"
                    rerun()
        elif step == "resume":
            uploaded_resume = st.file_uploader(
                "Upload resume",
                type=["pdf", "docx", "txt"],
                key="resume_upload",
            )
            if uploaded_resume is not None:
                st.session_state.setup_resume = uploaded_resume
            resume = st.session_state.get("setup_resume")
            if st.button("Continue", key="setup_resume_continue", type="primary"):
                if not resume:
                    st.error("Please upload your resume.")
                else:
                    st.session_state.setup_step = "mode"
                    st.session_state.setup_typing_step = "mode"
                    rerun()
        else:
            mode = st.radio(
                "Interview mode",
                ["text", "video"],
                format_func=lambda value: value.title(),
                horizontal=True,
                key="setup_mode",
            )
            st.caption(
                "By starting, you consent to provider processing of your resume and answers. "
                "Raw audio/video is not recorded."
            )
            if st.button("Start interview", type="primary", key="start_interview"):
                _start_interview(name, role, resume, mode)
