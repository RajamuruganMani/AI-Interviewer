from streamlit.testing.v1 import AppTest


def test_video_interview_has_no_question_or_transcript_form():
    app = AppTest.from_string(
        "import streamlit as st\n"
        "from models.schemas import CandidateProfile, InterviewConfig, InterviewSession, Question\n"
        "from services.avatar_service import AvatarService\n"
        "from views.video_interview import render\n"
        "AvatarService.configured = lambda self: False\n"
        "AvatarService.embed_url = lambda self: 'https://example.test/mock-avatar'\n"
        "st.session_state.interview = InterviewSession(\n"
        "    session_id='video-test',\n"
        "    profile=CandidateProfile(name='Test Candidate', target_role='Developer'),\n"
        "    config=InterviewConfig(mode='video', duration_limit=3),\n"
        "    questions=[Question(question_id='q1', category='technical', text='Do not show this question')],\n"
        ")\n"
        "render()\n"
    ).run()

    assert not app.error
    assert not app.text_area
    rendered_messages = "\n".join(element.value for element in app.markdown)
    assert "Do not show this question" not in rendered_messages
    assert "Live video is not configured" in "\n".join(element.value for element in app.warning)


def test_video_interview_shows_three_minute_timer():
    app = AppTest.from_string(
        "import streamlit as st\n"
        "from models.schemas import CandidateProfile, InterviewConfig, InterviewSession\n"
        "from services.avatar_service import AvatarService\n"
        "import streamlit.components.v1 as components\n"
        "from views.video_interview import render\n"
        "AvatarService.configured = lambda self: True\n"
        "AvatarService.embed_url = lambda self: 'https://example.test/mock-avatar'\n"
        "components.iframe = lambda *args, **kwargs: st.markdown('Live video embed')\n"
        "st.session_state.interview = InterviewSession(\n"
        "    session_id='video-timer-test',\n"
        "    profile=CandidateProfile(name='Test Candidate', target_role='Developer'),\n"
        "    config=InterviewConfig(mode='video', duration_limit=3),\n"
        ")\n"
        "render()\n"
    ).run()

    assert not app.error
    rendered_messages = "\n".join(element.value for element in app.markdown)
    assert "03:00" in rendered_messages


def test_video_interview_ends_when_its_deadline_expires():
    app = AppTest.from_string(
        "import time\n"
        "import streamlit as st\n"
        "from models.schemas import CandidateProfile, InterviewConfig, InterviewSession\n"
        "from services.avatar_service import AvatarService\n"
        "from views.video_interview import render, render_complete\n"
        "AvatarService.configured = lambda self: True\n"
        "AvatarService.embed_url = lambda self: 'https://example.test/mock-avatar'\n"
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

    assert not app.error
    assert app.session_state["screen"] == "video_complete"
    assert app.session_state["interview"].state == "Complete"
    assert not app.text_area
