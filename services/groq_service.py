import json
import os
import time
from typing import Any, Optional

from models.schemas import CandidateProfile, Question
from utils.validation import redact_contact_info


class GroqServiceError(RuntimeError):
    pass


class GroqService:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.model = model or os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        self.client = None
        if self.api_key:
            try:
                from groq import Groq
                self.client = Groq(api_key=self.api_key, timeout=30)
            except Exception:
                self.client = None

    def configured(self) -> bool:
        return self.client is not None

    def _chat(self, system: str, user: str, temperature: float = 0.2, max_tokens: int = 2000) -> str:
        if not self.client:
            raise GroqServiceError("Groq is not configured. Add GROQ_API_KEY to Streamlit secrets or .env.")
        last_error = None
        for attempt in range(3):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    response_format={"type": "json_object"},
                )
                return response.choices[0].message.content
            except Exception as exc:
                last_error = exc
                if attempt == 2:
                    break
                time.sleep(0.5 * (attempt + 1))
        raise GroqServiceError(f"Groq request failed: {type(last_error).__name__}") from last_error

    @staticmethod
    def _json(content: str) -> dict:
        content = content.strip()
        if content.startswith("```"):
            content = content.strip("`")
            content = content[content.find("{"):content.rfind("}") + 1]
        return json.loads(content)

    def analyse_resume(self, resume_text: str, name: str, target_role: str) -> CandidateProfile:
        safe_text = redact_contact_info(resume_text[:50000])
        if not self.configured():
            words = [word.strip(".,:;") for word in safe_text.replace("\n", " ").split()]
            skills = list(dict.fromkeys(word for word in words if len(word) >= 4))[:12]
            return CandidateProfile(
                candidate_id="",
                name=name,
                target_role=target_role,
                skills=skills,
                experience=[],
                education=[],
                projects=[],
                summary=f"Resume extracted for the {target_role} role. Review the profile and correct it before continuing.",
            )
        prompt = open("prompts/resume_analysis.txt", encoding="utf-8").read()
        raw = self._chat(prompt, json.dumps({
            "candidate_name": name,
            "target_role": target_role,
            "resume": safe_text,
        }))
        data = self._json(raw)
        data.update(candidate_id=data.get("candidate_id") or "", name=name, target_role=target_role)
        return CandidateProfile.model_validate(data) if hasattr(CandidateProfile, "model_validate") else CandidateProfile.parse_obj(data)

    def plan_interview(self, profile: CandidateProfile, config, job_description: str = "") -> list[Question]:
        prompt = open("prompts/interview_plan.txt", encoding="utf-8").read()
        if not self.configured():
            role = profile.target_role
            templates = [
                ("technical", f"Explain a core technical concept or process you would use as a {role}."),
                ("experience", "Describe a recent project where you solved a difficult problem."),
                ("behavioural", "Tell me about a time you had to work through disagreement on a team."),
                ("technical", f"What technical trade-off would you evaluate before implementing a {role} solution?"),
                ("experience", "What was the most important lesson from a project you worked on?"),
                ("behavioural", "Describe how you prioritize work when requirements and deadlines change."),
                ("technical", "How would you test or validate that a solution is reliable?"),
                ("experience", "What skill or result from your resume are you most proud of?"),
            ]
            return [
                Question(question_id=f"q{index:02d}", category=category, text=text,
                         criteria=["Accuracy", "Relevance", "Reasoning", "Clarity", "Concrete evidence"])
                for index, (category, text) in enumerate(templates[:config.question_count], start=1)
            ]
        raw = self._chat(prompt, json.dumps({
            "target_role": profile.target_role,
            "profile": profile.model_dump() if hasattr(profile, "model_dump") else profile.dict(),
            "difficulty": config.difficulty,
            "language": config.language,
            "question_count": config.question_count,
            "job_description": job_description,
        }, default=str), temperature=0.5)
        data = self._json(raw)
        items = data.get("questions", data if isinstance(data, list) else [])
        questions = []
        for index, item in enumerate(items[:config.question_count], start=1):
            item.setdefault("question_id", f"q{index:02d}")
            questions.append(Question.model_validate(item) if hasattr(Question, "model_validate") else Question.parse_obj(item))
        return questions

    def follow_up(self, question: Question, answer: str) -> str:
        prompt = open("prompts/follow_up.txt", encoding="utf-8").read()
        raw = self._chat(prompt, json.dumps({
            "question": question.model_dump() if hasattr(question, "model_dump") else question.dict(),
            "answer": answer,
        }))
        data = self._json(raw)
        return str(data.get("clarification_question", "")).strip()

    def evaluate_answer(self, question: Question, turn_answer: str) -> dict:
        prompt = open("prompts/evaluation.txt", encoding="utf-8").read()
        words = [word for word in turn_answer.split() if word.strip()]
        normalized_answer = " ".join(turn_answer.casefold().split()).strip(" .,!?;:'\"")
        placeholders = {
            "demo",
            "test",
            "n/a",
            "na",
            "skip",
            "pass",
            "idk",
            "i don't know",
            "don't know",
            "not sure",
            "no idea",
        }
        if len(words) < 3 or normalized_answer in placeholders:
            return {
                "dimension_ratings": {
                    "correctness": 0,
                    "relevance": 0,
                    "depth": 0,
                    "clarity": 0,
                    "examples": 0,
                },
                "evidence": [],
                "feedback": "This response does not provide enough information to assess the answer.",
                "improved_answer_outline": (
                    "Answer the question directly, explain your reasoning, and include "
                    "a relevant example."
                ),
            }

        if not self.configured():
            length = len(words)
            rating = 3 if length >= 50 else 2 if length >= 20 else 1
            return {
                "dimension_ratings": {
                    "correctness": rating,
                    "relevance": rating,
                    "depth": rating if length >= 35 else max(1, rating - 1),
                    "clarity": rating,
                    "examples": rating if length >= 40 else 1,
                },
                "evidence": [turn_answer[:180]] if turn_answer else [],
                "feedback": "Add a concrete example and explicitly explain the trade-offs behind your decision.",
                "improved_answer_outline": "State the approach, explain why it fits, describe trade-offs, and add one concrete result.",
            }
        raw = self._chat(prompt, json.dumps({
            "question": question.model_dump() if hasattr(question, "model_dump") else question.dict(),
            "candidate_answer": turn_answer,
        }))
        return self._json(raw)

