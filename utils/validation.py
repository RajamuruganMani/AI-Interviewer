import re
from typing import Iterable


MAX_NAME_LENGTH = 100
MAX_TEXT_LENGTH = 10000


def clean_text(text: str, max_length: int = MAX_TEXT_LENGTH) -> str:
    text = (text or "").strip()
    return text[:max_length]


def validate_name(name: str) -> str:
    value = clean_text(name, MAX_NAME_LENGTH)
    if not value:
        raise ValueError("Candidate name is required.")
    if len(value) > MAX_NAME_LENGTH:
        raise ValueError("Candidate name must be 100 characters or fewer.")
    return value


def validate_role(role: str) -> str:
    value = clean_text(role, 200)
    if not value:
        raise ValueError("Target role is required.")
    return value


def redact_contact_info(text: str) -> str:
    text = re.sub(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", "[email]", text)
    text = re.sub(r"(?<!\d)(?:\+?\d[\d\s().-]{7,}\d)(?!\d)", "[phone]", text)
    text = re.sub(r"(?i)\bhttps?://\S+", "[link]", text)
    return text
