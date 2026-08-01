import hashlib
from pathlib import Path
from typing import Union

from pypdf import PdfReader


def content_hash(text: Union[str, bytes]) -> str:
    if isinstance(text, str):
        text = text.encode("utf-8")
    digest = hashlib.sha256(text).hexdigest()
    return f"sha256:{digest}"


def extract_text_from_pdf(pdf_path: Path) -> str:
    reader = PdfReader(pdf_path)
    pages = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        pages.append(page_text)
    return "\n".join(pages)
