import os
from pathlib import Path
from urllib.parse import quote

import streamlit as st
from dotenv import dotenv_values


ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class AvatarServiceError(RuntimeError):
    pass


def _setting(name: str) -> str | None:
    value = os.getenv(name)
    if value:
        return value
    value = dotenv_values(ENV_FILE).get(name)
    if value:
        return value.strip()
    try:
        value = st.secrets.get(name)
    except FileNotFoundError:
        return None
    return str(value).strip() if value else None


class AvatarService:
    def __init__(self, agent_id: str | None = None):
        self.agent_id = (
            agent_id if agent_id is not None else _setting("BEYOND_PRESENCE_AGENT_ID")
        )

    def configured(self) -> bool:
        return bool(self.agent_id)

    def embed_url(self) -> str:
        if not self.agent_id:
            raise AvatarServiceError(
                "Set BEYOND_PRESENCE_AGENT_ID in .env or Streamlit secrets to enable video mode."
            )
        return f"https://bey.chat/{quote(self.agent_id, safe='')}"
