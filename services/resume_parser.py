import io
from pathlib import PurePath
from typing import Optional


MAX_UPLOAD_BYTES = 5 * 1024 * 1024


class ResumeParseError(ValueError):
    pass


def validate_resume(uploaded_file, max_bytes: int = MAX_UPLOAD_BYTES) -> tuple[str, bytes]:
    name = getattr(uploaded_file, "name", "resume")
    suffix = PurePath(name).suffix.lower()
    if suffix not in {".pdf", ".docx", ".txt"}:
        raise ResumeParseError("Unsupported file type. Upload PDF, DOCX or TXT.")
    data = uploaded_file.getvalue() if hasattr(uploaded_file, "getvalue") else uploaded_file.read()
    if not data:
        raise ResumeParseError("The uploaded file is empty.")
    if len(data) > max_bytes:
        raise ResumeParseError("Resume exceeds the 5 MB upload limit.")

    if suffix == ".pdf" and not data.startswith(b"%PDF"):
        raise ResumeParseError("The PDF signature is invalid or the file is corrupt.")
    if suffix == ".docx" and not data.startswith(b"PK"):
        raise ResumeParseError("The DOCX signature is invalid or the file is corrupt.")
    return suffix, data


def extract_text(uploaded_file) -> str:
    suffix, data = validate_resume(uploaded_file)
    try:
        if suffix == ".pdf":
            try:
                from pypdf import PdfReader
            except ImportError:
                try:
                    from PyPDF2 import PdfReader
                except ImportError:
                    raise ResumeParseError("PDF support is not installed.")
            reader = PdfReader(io.BytesIO(data))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
        elif suffix == ".docx":
            from docx import Document
            document = Document(io.BytesIO(data))
            text = "\n".join(p.text for p in document.paragraphs)
        else:
            text = data.decode("utf-8")
    except ResumeParseError:
        raise
    except Exception as exc:
        raise ResumeParseError("The resume could not be parsed. It may be corrupt or encrypted.") from exc

    text = " ".join(text.split())
    if len(text) < 40:
        raise ResumeParseError("No readable resume text was found. Upload a text-based PDF or a DOCX/TXT file.")
    return text[:50000]


def parse_resume(uploaded_file) -> str:
    return extract_text(uploaded_file)

