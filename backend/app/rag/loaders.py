from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader


def extract_text(path: Path, content_type: str) -> str:
    suffix = path.suffix.lower()
    if content_type == "application/pdf" or suffix == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if (
        content_type
        == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        or suffix == ".docx"
    ):
        doc = DocxDocument(str(path))
        return "\n".join(paragraph.text for paragraph in doc.paragraphs)

    return path.read_text(encoding="utf-8", errors="ignore")

