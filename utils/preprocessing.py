"""Small, dependency-light text cleanup and document extraction helpers."""
from io import BytesIO
import re
from pypdf import PdfReader


def clean_text(text: str) -> str:
    """Normalize whitespace without changing the article's wording."""
    if not isinstance(text, str):
        return ""
    return re.sub(r"\s+", " ", text).strip()


def word_count(text: str) -> int:
    """Count whitespace-delimited words after normalization."""
    return len(clean_text(text).split())


def extract_uploaded_text(uploaded_file) -> str:
    """Extract UTF-8 text from TXT or text-bearing PDF uploads."""
    name = uploaded_file.name.lower()
    payload = uploaded_file.getvalue()
    if name.endswith(".txt"):
        return payload.decode("utf-8", errors="replace").strip()
    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(payload))
        return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    raise ValueError("Upload a .txt or .pdf file.")
