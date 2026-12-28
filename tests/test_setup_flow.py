from streamlit.testing.v1 import AppTest


def setup_app():
    app_code = '''
import streamlit as st
from views.setup import render

class FakeUpload:
    name = "resume.txt"
    def getvalue(self):
        return b"Python developer with experience building APIs and data systems."

def fake_file_uploader(*args, **kwargs):
    upload = FakeUpload()
    st.session_state["resume"] = upload
    return upload

st.file_uploader = fake_file_uploader
render()
'''
    return AppTest.from_string(app_code).run()


def advance_setup_to_role(app):
    app.text_input[0].set_value("Test Candidate").run()
    app.button[0].click().run()
    return app


def advance_setup_to_mode(app, role_choice=None):
    advance_setup_to_role(app)
    if role_choice is not None:
        app.selectbox[0].set_value(role_choice).run()
    app.button[0].click().run()
    app.button[0].click().run()
    return app


def test_resume_setup_starts_interview_directly_without_review_screen():
    app = advance_setup_to_mode(setup_app())
    app.button[0].click().run()

    assert not app.error
    assert app.session_state["screen"] == "text"
    assert app.session_state["profile"].name == "Test Candidate"
    assert len(app.session_state["interview"].questions) == 8
    assert app.session_state["interview"].profile.target_role == "Python Developer"


def test_video_mode_starts_video_interview_directly():
    app = advance_setup_to_mode(setup_app())
    app.radio[0].set_value("video")
    app.button[0].click().run()

    assert not app.error
    assert app.session_state["screen"] == "video"
    assert app.session_state["config"].duration_limit == 3


def test_selected_role_survives_setup_step_changes(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    app = advance_setup_to_mode(setup_app(), "Java Developer")
    app.button[0].click().run()

    assert not app.error
    assert app.session_state["interview"].profile.target_role == "Java Developer"
    assert "Java Developer" in app.session_state["interview"].questions[0].text
    assert "Python" not in app.session_state["interview"].questions[0].text


def test_score_screen_displays_detailed_report_and_pdf_download():
    app = AppTest.from_string(
        'import streamlit as st\n'
        'from models.schemas import CandidateProfile, InterviewConfig, InterviewSession, Question, QuestionEvaluation, Turn\n'
        'from services.report_service import ReportService\n'
        'profile = CandidateProfile(name="Test Candidate", target_role="Developer")\n'
        'question = Question(question_id="q1", category="technical", text="How would you design an API?")\n'
        'session = InterviewSession(\n'
        '    session_id="result-ui-test", profile=profile, config=InterviewConfig(question_count=1),\n'
        '    questions=[question], turns=[Turn(turn_id="t1", question_id="q1", answer_text="I would add retries.", status="committed")],\n'
        ')\n'
        'evaluation = QuestionEvaluation(\n'
        '    question_id="q1", dimension_ratings={"correctness": 3, "relevance": 3, "depth": 3, "clarity": 3, "examples": 3},\n'
        '    feedback="Good answer.", improved_answer_outline="Add a concrete example.", score=75,\n'
        ')\n'
        'st.session_state.interview = session\n'
        'st.session_state.score = 82.5\n'
        'st.session_state.demo_testing_outcome = False\n'
        'st.session_state.interview_report = ReportService.build(\n'
        '    session, 82.5, "1/1", {"correctness": 75, "relevance": 75, "depth": 75, "clarity": 75, "examples": 75}, [evaluation]\n'
        ')\n'
        'from views.results import render\n'
        'render()\n'
    ).run(timeout=10)

    assert not app.error
    assert len(app.metric) == 2
    assert app.metric[0].label == "Overall score"
    assert app.metric[0].value == "82.5/100"
    assessment_markup = "\n".join(element.value for element in app.markdown)
    assert "Good performance; targeted improvement" in assessment_markup
    assert "Performance by skill" in [item.value for item in app.subheader]
    assert "Score by question" in [item.value for item in app.subheader]
    assert len(app.get("download_button")) == 1


def test_demo_marker_results_show_score_without_report_or_download():
    app = AppTest.from_string(
        'import streamlit as st\n'
        'from models.schemas import CandidateProfile, InterviewConfig, InterviewSession, Question, Turn\n'
        'session = InterviewSession(\n'
        '    session_id="demo-result-ui-test",\n'
        '    profile=CandidateProfile(name="Demo Candidate", target_role="Developer"),\n'
        '    config=InterviewConfig(question_count=1),\n'
        '    questions=[Question(question_id="q1", category="technical", text="Question?")],\n'
        '    turns=[Turn(turn_id="t1", question_id="q1", answer_text="demo", status="committed")],\n'
        ')\n'
        'st.session_state.interview = session\n'
        'st.session_state.score = 100.0\n'
        'st.session_state.demo_testing_outcome = True\n'
        'st.session_state.interview_report = None\n'
        'from views.results import render\n'
        'render()\n'
    ).run()

    assert not app.error
    assert app.metric[0].label == "Score Available"
    assert app.metric[0].value == "100.0/100"
    assert "General Testing Outcome" in [item.value for item in app.subheader]
    assert len(app.get("download_button")) == 0
