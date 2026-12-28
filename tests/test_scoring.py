from services.evaluation_service import question_score, EvaluationService
from models.schemas import CandidateProfile, InterviewConfig, InterviewSession, Question
from services.interview_service import InterviewService


def test_known_rubric_calculation():
    assert question_score({
        "correctness": 3,
        "relevance": 4,
        "depth": 3,
        "clarity": 3,
        "examples": 2,
    }) == 80.0


def test_ratings_are_clamped():
    ratings = EvaluationService.validate_ratings({
        "dimension_ratings": {
            "correctness": 99,
            "relevance": -4,
            "depth": 2,
            "clarity": 3,
            "examples": 1,
        }
    })
    assert ratings["correctness"] == 4
    assert ratings["relevance"] == 0


def test_exact_demo_answer_gets_full_credit_only_in_demo_access():
    demo_payload = EvaluationService.demo_answer_payload(
        "demo",
        demo_access=True,
        authenticated=False,
    )

    assert demo_payload is not None
    assert EvaluationService.evaluate_payload("q1", demo_payload).score == 100.0


def test_demo_override_does_not_apply_to_users_or_other_answers():
    assert EvaluationService.demo_answer_payload(
        "demo",
        demo_access=True,
        authenticated=True,
    ) is None
    assert EvaluationService.demo_answer_payload(
        "demo",
        demo_access=False,
        authenticated=False,
    ) is None
    for answer in ("Demo", "DEMO", " demo", "demo "):
        assert EvaluationService.demo_answer_payload(
            answer,
            demo_access=True,
            authenticated=False,
        ) is None


def test_four_demo_answers_and_four_unanswered_questions_score_fifty():
    questions = [
        Question(question_id=f"q{index}", category="technical", text=f"Question {index}")
        for index in range(1, 9)
    ]
    session = InterviewSession(
        session_id="demo-session",
        profile=CandidateProfile(name="Demo", target_role="Developer"),
        config=InterviewConfig(question_count=8),
        questions=questions,
    )
    evaluations = []

    for question in questions[:4]:
        InterviewService.commit_answer(session, question.question_id, "demo")
        payload = EvaluationService.demo_answer_payload(
            "demo",
            demo_access=True,
            authenticated=False,
        )
        evaluations.append(EvaluationService.evaluate_payload(question.question_id, payload))

    for question in questions[4:]:
        InterviewService.commit_answer(session, question.question_id, "", skipped=True)
        evaluations.append(
            EvaluationService.evaluate_payload(
                question.question_id,
                {"dimension_ratings": {}},
            )
        )

    session.state = "Evaluating"
    assert EvaluationService.aggregate(session, evaluations)[0] == 50.0
