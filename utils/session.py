import uuid
from typing import Any, Dict


INTERVIEW_STATE_KEYS = {
    "screen",
    "interview",
    "profile",
    "config",
    "evaluations",
    "score",
    "interview_report",
    "demo_testing_outcome",
    "setup_step",
    "setup_candidate_name",
    "setup_target_role",
    "setup_custom_role",
    "setup_resume",
    "setup_typing_step",
    "setup_name_draft",
    "setup_role_choice",
    "setup_custom_role_draft",
    "setup_mode",
    "setup_prompt_seen",
    "target_role",
    "custom_role",
    "resume",
    "resume_upload",
    "job_description",
    "processing_answer",
    "preserve_error",
}
INTERVIEW_STATE_PREFIXES = (
    "answer_",
    "failed_answer_",
    "sofia_typed_question_",
    "text_interview_deadline_",
    "video_transcript_",
)


def new_session_id() -> str:
    return str(uuid.uuid4())


def new_turn_id(question_id: str) -> str:
    return f"{question_id}-{uuid.uuid4()}"


def reset_interview_state(state: Dict[str, Any]) -> None:
    for key in list(state):
        if key in INTERVIEW_STATE_KEYS or key.startswith(INTERVIEW_STATE_PREFIXES):
            state.pop(key, None)
    state["screen"] = "setup"


def clear_session_state(state: Dict[str, Any]) -> None:
    keep = {"__warning"}
    for key in list(state):
        if key not in keep:
            state.pop(key, None)
