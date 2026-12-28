from unittest.mock import Mock

import pytest
from streamlit.testing.v1 import AppTest


def assert_no_app_errors(app: AppTest) -> None:
    errors = [f"Streamlit error: {error.value}" for error in app.error]
    errors.extend(
        f"Streamlit exception: {exception.value}" for exception in app.exception
    )
    assert not errors, "\n".join(errors)


def test_video_interview_has_no_question_or_transcript_form(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(
        "services.avatar_service._setting", Mock(return_value=None)
    )
    monkeypatch.setattr(
        "views.video_interview.AvatarService.configured",
        Mock(return_value=False),
    )
    monkeypatch.setattr(
        "views.video_interview.AvatarService.embed_url",
        Mock(return_value="https://example.test/mock-avatar"),
    )

    app = AppTest.from_string(
        "import streamlit as st\n"
        "from models.schemas import CandidateProfile, InterviewConfig, InterviewSession, Question\n"
        "from views.video_interview import render\n"
        "st.session_state.interview = InterviewSession(\n"
        "    session_id='video-test',\n"
        "    profile=CandidateProfile(name='Test Candidate', target_role='Developer'),\n"
        "    config=InterviewConfig(mode='video', duration_limit=3),\n"
        "    questions=[Question(question_id='q1', category='technical', text='Do not show this question')],\n"
        ")\n"
        "render()\n"
    ).run()

    assert_no_app_errors(app)
    assert not app.text_area
    rendered_messages = "\n".join(element.value for element in app.markdown)
    assert "Do not show this question" not in rendered_messages
    assert "Live video is not configured" in "\n".join(element.value for element in app.warning)


def test_video_interview_shows_three_minute_timer(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(
        "services.avatar_service._setting", Mock(return_value=None)
    )
    monkeypatch.setattr(
        "views.video_interview.AvatarService.configured",
        Mock(return_value=True),
    )
    embed_url_mock = Mock(return_value="https://example.test/mock-avatar")
    monkeypatch.setattr(
        "views.video_interview.AvatarService.embed_url", embed_url_mock
    )
    iframe_mock = Mock()
    monkeypatch.setattr("streamlit.components.v1.iframe", iframe_mock)

    app = AppTest.from_string(
        "import streamlit as st\n"
        "from models.schemas import CandidateProfile, InterviewConfig, InterviewSession\n"
        "from views.video_interview import render\n"
        "st.session_state.interview = InterviewSession(\n"
        "    session_id='video-timer-test',\n"
        "    profile=CandidateProfile(name='Test Candidate', target_role='Developer'),\n"
        "    config=InterviewConfig(mode='video', duration_limit=3),\n"
        ")\n"
        "render()\n"
    ).run()

    assert_no_app_errors(app)
    rendered_messages = "\n".join(element.value for element in app.markdown)
    assert "03:00" in rendered_messages
    embed_url_mock.assert_called_once_with()
    iframe_mock.assert_called_once_with(
        "https://example.test/mock-avatar", height=560, scrolling=False
    )


def test_video_interview_ends_when_its_deadline_expires(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(
        "services.avatar_service._setting", Mock(return_value=None)
    )
    monkeypatch.setattr(
        "views.video_interview.AvatarService.configured",
        Mock(return_value=True),
    )
    monkeypatch.setattr(
        "views.video_interview.AvatarService.embed_url",
        Mock(return_value="https://example.test/mock-avatar"),
    )

    app = AppTest.from_string(
        "import time\n"
        "import streamlit as st\n"
        "from models.schemas import CandidateProfile, InterviewConfig, InterviewSession\n"
        "from views.video_interview import render, render_complete\n"
        "if 'interview' not in st.session_state:\n"
        "    st.session_state.interview = InterviewSession(\n"
        "        session_id='expired-video-test',\n"
        "        profile=CandidateProfile(name='Test Candidate', target_role='Developer'),\n"
        "        config=InterviewConfig(mode='video', duration_limit=3),\n"
        "    )\n"
        "    st.session_state.screen = 'video'\n"
        "    st.session_state['video_interview_deadline_expired-video-test'] = time.time() - 1\n"
        "if st.session_state.screen == 'video':\n"
        "    render()\n"
        "else:\n"
        "    render_complete()\n"
    ).run()

    assert_no_app_errors(app)
    assert app.session_state["screen"] == "video_complete"
    assert app.session_state["interview"].state == "Complete"
    assert not app.text_area
