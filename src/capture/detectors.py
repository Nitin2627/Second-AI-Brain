from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from src import config
from src.utils.text_extract import extract_text_from_pdf


@dataclass
class CaptureInput:
    type: str
    content: str
    original_filename: Optional[str] = None
    url: Optional[str] = None
    raw_bytes: Optional[bytes] = None


class CaptureError(ValueError):
    pass


def _is_valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in config.VALID_URL_SCHEMES and bool(parsed.netloc)


def _fetch_url(url: str) -> str:
    if not _is_valid_url(url):
        raise CaptureError("URL must use http or https and include a hostname.")

    response = requests.get(url, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    title = soup.title.string.strip() if soup.title and soup.title.string else url
    text = soup.get_text(separator=" ")
    snippet = " ".join(part.strip() for part in text.splitlines() if part.strip())
    if len(snippet) > 500:
        snippet = snippet[:500].strip()
    return f"{title}\n\n{snippet}".strip()


def _read_file_input(file_path: Path) -> CaptureInput:
    if not file_path.exists():
        raise CaptureError(f"File not found: {file_path}")
    if file_path.stat().st_size > config.MAX_FILE_SIZE_MB * 1024 * 1024:
        raise CaptureError(f"File size exceeds {config.MAX_FILE_SIZE_MB} MB.")

    raw_bytes = file_path.read_bytes()
    if file_path.suffix.lower() == ".pdf":
        extracted_text = extract_text_from_pdf(file_path)
        return CaptureInput(
            type="file",
            content=extracted_text,
            original_filename=file_path.name,
            raw_bytes=raw_bytes,
        )

    return CaptureInput(
        type="file",
        content=file_path.read_text(encoding="utf-8", errors="ignore"),
        original_filename=file_path.name,
        raw_bytes=raw_bytes,
    )


def detect_input(text: Optional[str] = None, url: Optional[str] = None, file_path: Optional[Path] = None) -> CaptureInput:
    provided = [value is not None for value in (text, url, file_path)]
    if sum(provided) != 1:
        raise CaptureError("Provide exactly one capture source: text, url, or file path.")

    if text is not None:
        if not text.strip():
            raise CaptureError("Text note cannot be empty.")
        return CaptureInput(type="note", content=text.strip())

    if url is not None:
        payload = _fetch_url(url.strip())
        return CaptureInput(type="link", content=payload, url=url.strip())

    if file_path is not None:
        return _read_file_input(file_path)

    raise CaptureError("No valid input provided.")
