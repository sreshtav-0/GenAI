"""Turn an upload into text. The filename is never used as a path."""
from io import BytesIO

from config import settings
from src.sanitize import sanitize_text


def read_upload(filename, payload):
    if payload is None:
        raise ValueError("No file was uploaded.")
    if len(payload) > settings.MAX_UPLOAD_BYTES:
        raise ValueError("File is larger than 2 MB.")
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ValueError("Install pypdf to read PDF files, or paste the text.") from exc
        reader = PdfReader(BytesIO(payload))
        pages = reader.pages[: settings.MAX_PDF_PAGES]
        text = "\n".join((page.extract_text() or "") for page in pages)
        if len(reader.pages) > settings.MAX_PDF_PAGES:
            text += "\n"
    else:
        text = payload.decode("utf-8", errors="replace")
    clean, warnings = sanitize_text(text)
    if not clean.strip():
        raise ValueError("The file had no readable text.")
    return clean, warnings
