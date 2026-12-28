import io
import pytest

from services.resume_parser import ResumeParseError, extract_text, validate_resume


class Upload:
    def __init__(self, name, data):
        self.name = name
        self._data = data
    def getvalue(self):
        return self._data
    def read(self):
        return self._data


def test_reject_unsupported_extension():
    with pytest.raises(ResumeParseError, match="Unsupported"):
        validate_resume(Upload("resume.exe", b"abc"))


def test_reject_empty_resume():
    with pytest.raises(ResumeParseError, match="empty"):
        validate_resume(Upload("resume.txt", b""))


def test_reject_oversized_resume():
    with pytest.raises(ResumeParseError, match="5 MB"):
        validate_resume(Upload("resume.txt", b"x" * (5 * 1024 * 1024 + 1)))


def test_extract_txt():
    text = extract_text(Upload("resume.txt", b"Python developer with experience building APIs and data systems."))
    assert "Python developer" in text
