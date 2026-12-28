import pytest

from services.groq_service import GroqService


def _unexpected_groq_request(*args, **kwargs):
    raise AssertionError("Tests must not make live Groq requests.")


@pytest.fixture(autouse=True)
def isolate_external_services(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("BEYOND_PRESENCE_AGENT_ID", raising=False)
    monkeypatch.setattr(GroqService, "_chat", _unexpected_groq_request)
