from models.schemas import CandidateProfile, InterviewConfig, Question
from services.groq_service import GroqService


def test_prompt_files_load_when_current_directory_is_outside_project(
    monkeypatch, tmp_path
):
    monkeypatch.chdir(tmp_path)
    service = GroqService()
    profile = CandidateProfile(name="Test", target_role="Java Developer")
    question = Question(
        question_id="q01",
        category="technical",
        text="How would you design a Java service?",
    )

    interview_questions = service.plan_interview(
        profile, InterviewConfig(question_count=2)
    )
    evaluation = service.evaluate_answer(question, "Demo")

    assert len(interview_questions) == 2
    assert "Java Developer" in interview_questions[0].text
    assert evaluation["dimension_ratings"]["correctness"] == 0
