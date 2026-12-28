from models.schemas import CandidateProfile, InterviewConfig, InterviewSession, Question
from services.evaluation_service import EvaluationService
from services.interview_service import InterviewService
from views.text_interview import _complete_timed_out_interview


def make_session():
    profile = CandidateProfile(name="Test", target_role="Python Developer")
    questions = [Question(question_id=f"q{i}", category="technical", text=f"Question {i}") for i in range(1, 4)]
    return InterviewSession(
        session_id="session",
        profile=profile,
        config=InterviewConfig(question_count=3),
        questions=questions,
    )


def test_duplicate_answer_is_ignored():
    session = make_session()
    first = InterviewService.commit_answer(session, "q1", "first")
    second = InterviewService.commit_answer(session, "q1", "second")
    assert first.turn_id == second.turn_id
    assert len(session.turns) == 1


def test_skip_is_committed():
    session = make_session()
    turn = InterviewService.commit_answer(session, "q1", "", skipped=True)
    assert turn.status == "skipped"
    assert turn.answer_text == ""


def test_timeout_marks_unanswered_questions_skipped_and_scores_them_zero():
    session = make_session()
    InterviewService.commit_answer(session, "q1", "A submitted answer.")
    evaluations = [
        EvaluationService.evaluate_payload(
            "q1",
            {"dimension_ratings": {key: 4 for key in (
                "correctness", "relevance", "depth", "clarity", "examples"
            )}},
        )
    ]

    _complete_timed_out_interview(session, evaluations)

    assert session.current_index == len(session.questions)
    assert session.state == "Evaluating"
    assert {turn.question_id: turn.status for turn in session.turns} == {
        "q1": "committed",
        "q2": "skipped",
        "q3": "skipped",
    }
    assert {evaluation.question_id: evaluation.score for evaluation in evaluations} == {
        "q1": 100.0,
        "q2": 0.0,
        "q3": 0.0,
    }
