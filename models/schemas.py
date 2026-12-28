from datetime import datetime
from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field


VIDEO_INTERVIEW_DURATION_MINUTES = 3


class CandidateProfile(BaseModel):
    candidate_id: str = ""
    name: str
    target_role: str
    skills: List[str] = Field(default_factory=list)
    experience: List[str] = Field(default_factory=list)
    education: List[str] = Field(default_factory=list)
    projects: List[str] = Field(default_factory=list)
    summary: str = ""


class InterviewConfig(BaseModel):
    mode: Literal["text", "video"] = "text"
    difficulty: Literal["beginner", "intermediate", "advanced"] = "intermediate"
    language: str = "English"
    question_count: int = Field(default=8, ge=1, le=20)
    duration_limit: int = Field(default=20, ge=1, le=180)
    optional_job_description: str = ""


class Question(BaseModel):
    question_id: str
    category: str
    text: str
    criteria: List[str] = Field(default_factory=list)
    resume_evidence_ref: Optional[str] = None


class Turn(BaseModel):
    turn_id: str
    question_id: str
    answer_text: str = ""
    clarification_question: str = ""
    clarification_answer: str = ""
    status: Literal["pending", "answered", "skipped", "committed"] = "pending"
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class InterviewSession(BaseModel):
    session_id: str
    profile: CandidateProfile
    config: InterviewConfig
    questions: List[Question] = Field(default_factory=list)
    turns: List[Turn] = Field(default_factory=list)
    current_index: int = 0
    state: str = "Setup"
    provider_session_id: Optional[str] = None


class QuestionEvaluation(BaseModel):
    question_id: str
    dimension_ratings: Dict[str, int]
    evidence: List[str] = Field(default_factory=list)
    feedback: str
    improved_answer_outline: str = ""
    score: float = 0.0


class InterviewReport(BaseModel):
    session_id: str
    completion_status: Literal["complete", "partial"]
    coverage: str
    overall_score: Optional[float] = None
    dimension_scores: Dict[str, float] = Field(default_factory=dict)
    evaluations: List[QuestionEvaluation] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)
    gaps: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
