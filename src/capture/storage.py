import json
from dataclasses import dataclass
from pathlib import Path

from src import config
from src.utils.ids import generate_id
from src.utils.timestamps import utc_now
from src.utils.text_extract import content_hash


@dataclass
class CaptureResult:
    id: str
    raw_path: Path
    meta_path: Path
    text_sidecar_path: Path | None = None


def _sanitize_filename(value: str) -> str:
    return value.replace(" ", "_").replace("/", "-")


def _filename_base(capture_type: str, original_filename: str | None = None) -> str:
    timestamp = utc_now()
    suffix = original_filename or capture_type
    return f"{timestamp}_{generate_id()}_{_sanitize_filename(suffix)}"


def store_capture(capture_input) -> CaptureResult:
    config.ensure_dirs()
    item_id = generate_id()
    base_name = _filename_base(capture_input.type, capture_input.original_filename)

    if capture_input.type == "file" and capture_input.original_filename:
        raw_path = config.RAW_DIR / f"{base_name}{Path(capture_input.original_filename).suffix}"
    else:
        raw_path = config.RAW_DIR / f"{base_name}.txt"

    meta_path = config.RAW_DIR / f"{base_name}.meta.json"
    text_sidecar_path = None

    if raw_path.exists() or meta_path.exists():
        raise FileExistsError("Capture output file already exists.")

    if capture_input.raw_bytes is not None:
        raw_path.write_bytes(capture_input.raw_bytes)
        if capture_input.content:
            text_sidecar_path = config.RAW_DIR / f"{base_name}.txt"
            text_sidecar_path.write_text(capture_input.content, encoding="utf-8")
    else:
        raw_path.write_text(capture_input.content, encoding="utf-8")

    meta = {
        "id": item_id,
        "timestamp": utc_now(),
        "type": capture_input.type,
        "source": "cli",
        "original_filename": capture_input.original_filename,
        "url": capture_input.url,
        "raw_path": raw_path.name,
        "text_sidecar": text_sidecar_path.name if text_sidecar_path else None,
        "content_hash": content_hash(capture_input.content),
        "processed": False,
    }
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return CaptureResult(
        id=item_id,
        raw_path=raw_path,
        meta_path=meta_path,
        text_sidecar_path=text_sidecar_path,
    )
