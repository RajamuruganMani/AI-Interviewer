from services.groq_service import GroqService, GroqServiceError
from services.avatar_service import AvatarService, AvatarServiceError
from models.schemas import CandidateProfile, InterviewConfig, Question


def test_unconfigured_groq_uses_explicit_demo_fallback(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    service = GroqService()
    assert not service.configured()
    profile = CandidateProfile(name="Test", target_role="Python Developer")
    config = InterviewConfig(question_count=2)
    questions = service.plan_interview(profile, config)
    assert len(questions) == 2


def test_demo_placeholder_answer_receives_zero_ratings(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    service = GroqService()
    question = Question(
        question_id="q01",
        category="technical",
        text="How would you design a Java service?",
    )

    result = service.evaluate_answer(question, "Demo")

    assert result["dimension_ratings"] == {
        "correctness": 0,
        "relevance": 0,
        "depth": 0,
        "clarity": 0,
        "examples": 0,
    }


def test_fallback_interview_plan_uses_selected_role(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    service = GroqService()
    profile = CandidateProfile(name="Test", target_role="Java Developer")
    config = InterviewConfig(question_count=4)

    questions = service.plan_interview(profile, config)

    assert "Java Developer" in questions[0].text
    assert "Java Developer" in questions[3].text
    assert all("Python" not in question.text for question in questions)


def test_unconfigured_avatar_is_recoverable():
    service = AvatarService(agent_id="")
    assert not service.configured()
    try:
        service.embed_url()
    except AvatarServiceError as exc:
        assert "BEYOND_PRESENCE_AGENT_ID" in str(exc)
    else:
        raise AssertionError("Expected AvatarServiceError")


def test_managed_agent_embed_url_uses_https_and_encoded_id():
    service = AvatarService(agent_id="agent/id")

    assert service.configured()
    assert service.embed_url() == "https://bey.chat/agent%2Fid"
