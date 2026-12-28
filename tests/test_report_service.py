from io import BytesIO

from pypdf import PdfReader

from models.schemas import (
    CandidateProfile,
    InterviewConfig,
    InterviewSession,
    Question,
    QuestionEvaluation,
    Turn,
)
from services.report_service import ReportService


def _session(answer="A clear answer with an example."):
    question = Question(
        question_id="q1",
        category="technical",
        text="How would you design a reliable API?",
    )
    return InterviewSession(
        session_id="report-test",
        profile=CandidateProfile(name="José Candidate", target_role="Developer"),
        config=InterviewConfig(question_count=1),
        questions=[question],
        turns=[
            Turn(
                turn_id="t1",
                question_id="q1",
                answer_text=answer,
                status="committed",
            )
        ],
        current_index=1,
        state="Evaluating",
    )


def _report(session):
    evaluation = QuestionEvaluation(
        question_id="q1",
        dimension_ratings={
            "correctness": 4,
            "relevance": 3,
            "depth": 3,
            "clarity": 4,
            "examples": 3,
        },
        evidence=["Mentioned monitoring and retries."],
        feedback="A well-structured response with a practical example.",
        improved_answer_outline="Add a brief note about failure recovery.",
        score=85,
    )
    return ReportService.build(
        session,
        85,
        "1/1",
        {
            "correctness": 100,
            "relevance": 75,
            "depth": 75,
            "clarity": 100,
            "examples": 75,
        },
        [evaluation],
    )


def test_pdf_report_contains_summary_charts_and_question_feedback():
    session = _session()
    pdf = ReportService.to_pdf(_report(session), session)

    assert pdf.startswith(b"%PDF")
    text = "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(pdf)).pages)
    assert "AI Mock Interview Report" in text
    assert "José Candidate" in text
    assert "Dimension breakdown" in text
    assert "Question scores" in text
    assert "How would you design a reliable API?" in text
    assert "Mentioned monitoring and retries." in text
    assert "Suggested answer approach" in text


def test_demo_marker_suppresses_report_only_for_demo_access():
    demo_session = _session(answer="demo")
    demo_session.turns.append(
        Turn(
            turn_id="t2",
            question_id="q2",
            answer_text="A genuine answer",
            status="committed",
        )
    )
    genuine_demo_session = _session(answer="I would add monitoring and retries.")

    assert ReportService.is_demo_testing_outcome(
        demo_session,
        demo_access=True,
        authenticated=False,
    )
    assert not ReportService.is_demo_testing_outcome(
        genuine_demo_session,
        demo_access=True,
        authenticated=False,
    )
    assert not ReportService.is_demo_testing_outcome(
        demo_session,
        demo_access=False,
        authenticated=True,
    )
