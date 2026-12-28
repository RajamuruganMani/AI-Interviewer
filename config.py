import os
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Settings:
    groq_api_key: Optional[str] = os.getenv("GROQ_API_KEY")
    groq_model: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    beyond_presence_api_key: Optional[str] = os.getenv("BEYOND_PRESENCE_API_KEY")
    beyond_presence_agent_id: Optional[str] = os.getenv("BEYOND_PRESENCE_AGENT_ID")
    max_questions: int = int(os.getenv("MAX_QUESTIONS", "8"))
    max_video_minutes: int = int(os.getenv("MAX_VIDEO_MINUTES", "20"))
    max_upload_bytes: int = 5 * 1024 * 1024


def get_settings() -> Settings:
    return Settings()
