import time

import streamlit as st
import streamlit.components.v1 as components

from components.sofia import AVATAR
from models.schemas import VIDEO_INTERVIEW_DURATION_MINUTES
from services.avatar_service import AvatarService


def rerun():
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()


def _deadline_key(session) -> str:
    return f"video_interview_deadline_{session.session_id}"


@st.fragment(run_every=1)
def _render_video_timer() -> None:
    session = st.session_state.interview
    deadline = st.session_state[_deadline_key(session)]
    remaining = max(0, int(deadline - time.time() + 0.999))
    minutes, seconds = divmod(remaining, 60)
    urgency = " urgent" if remaining <= 30 else ""
    st.markdown(
        '<div class="interview-timer' + urgency + '" role="timer">'
        f'<span>Time remaining</span><strong>{minutes:02d}:{seconds:02d}</strong></div>',
        unsafe_allow_html=True,
    )

    if remaining == 0:
        session.state = "Complete"
        st.session_state.screen = "video_complete"
        rerun()


def render():
    session = st.session_state.interview
    avatar = AvatarService()
    if not avatar.configured():
        with st.container(key="video_interview_stage"):
            st.markdown(
                f"""
                <div class="sofia-header">
                  <div class="sofia-avatar">{AVATAR}</div>
                  <div class="sofia-identity"><strong>Sofia</strong><span>Live video interview</span></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.warning(
                "Live video is not configured. Set BEYOND_PRESENCE_AGENT_ID in .env "
                "or Streamlit secrets to start the video interview."
            )
        return

    deadline_key = _deadline_key(session)
    if deadline_key not in st.session_state:
        st.session_state[deadline_key] = (
            time.time() + VIDEO_INTERVIEW_DURATION_MINUTES * 60
        )
    if time.time() >= st.session_state[deadline_key]:
        session.state = "Complete"
        st.session_state.screen = "video_complete"
        rerun()
        return

    with st.container(key="video_interview_stage"):
        st.markdown(
            f"""
            <div class="sofia-header">
              <div class="sofia-avatar">{AVATAR}</div>
              <div class="sofia-identity"><strong>Sofia</strong><span>Live video interview</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.container(key="video_interview_timer"):
            _render_video_timer()

        components.iframe(avatar.embed_url(), height=560, scrolling=False)

def render_complete():
    with st.container(key="video_interview_stage"):
        st.markdown(
            '<div class="dashboard-eyebrow">INTERVIEW COMPLETE</div>',
            unsafe_allow_html=True,
        )
        st.title("Your video interview is complete")
        st.caption(
            "The three-minute video session has ended. This conversation is not "
            "transcribed or scored by the app."
        )

