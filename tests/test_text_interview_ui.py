from components.sofia import message
from streamlit.testing.v1 import AppTest


def test_first_sofia_prompt_includes_typing_transition_and_escaped_question():
    markup = message("<script>alert('x')</script>", show_typing=True)

    assert "Sofia is typing..." in markup
    assert 'class="conversation-row sofia typing-row"' in markup
    assert 'class="conversation-row sofia question-row"' in markup
    assert "&lt;script&gt;alert(&#x27;x&#x27;)&lt;/script&gt;" in markup


def test_repeated_sofia_prompt_renders_message_without_typing_transition():
    markup = message("Tell me about your experience.")

    assert "Tell me about your experience." in markup
    assert "Sofia is typing..." not in markup


def test_text_interview_shows_only_the_current_question():
    app = AppTest.from_string(
        "import streamlit as st\n"
        "from models.schemas import CandidateProfile, InterviewConfig, InterviewSession, Question, Turn\n"
        "from views.text_interview import render\n"
        "profile = CandidateProfile(name='Test Candidate', target_role='Developer')\n"
        "questions = [\n"
        "    Question(question_id='q1', category='technical', text='Previous question?'),\n"
        "    Question(question_id='q2', category='technical', text='Current question?'),\n"
        "]\n"
        "st.session_state.interview = InterviewSession(\n"
        "    session_id='test-session', profile=profile, config=InterviewConfig(),\n"
        "    questions=questions, current_index=1,\n"
        "    turns=[Turn(turn_id='t1', question_id='q1', answer_text='Previous answer', status='committed')],\n"
        ")\n"
        "render()\n"
    ).run()

    rendered_messages = "\n".join(element.value for element in app.markdown)
    assert "Current question?" in rendered_messages
    assert "Previous question?" not in rendered_messages
    assert "Previous answer" not in rendered_messages
