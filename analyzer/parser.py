"""Step 1: read text out of an uploaded resume (PDF, DOCX or TXT)."""
import io
import pathlib

import docx
import pdfplumber

ALLOWED = {".pdf", ".docx", ".txt"}


def extract_text(filename: str, data: bytes) -> str:
    ext = pathlib.Path(filename).suffix.lower()
    if ext not in ALLOWED:
        raise ValueError(f"Unsupported file type '{ext}'. Use PDF, DOCX or TXT.")
    if ext == ".pdf":
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            text = "\n".join((page.extract_text() or "") for page in pdf.pages)
    elif ext == ".docx":
        document = docx.Document(io.BytesIO(data))
        parts = [p.text for p in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                parts.extend(cell.text for cell in row.cells)
        text = "\n".join(parts)
    else:
        text = data.decode("utf-8", errors="ignore")
    text = text.strip()
    if not text:
        raise ValueError("No readable text found. Scanned/image resumes are not supported.")
    return text
