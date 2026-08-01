from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "raw"
WIKI_DIR = ROOT / "wiki"
DATA_DIR = ROOT / "data"

MAX_FILE_SIZE_MB = 10
VALID_URL_SCHEMES = {"http", "https"}


def ensure_dirs() -> None:
    for directory in (RAW_DIR, WIKI_DIR, DATA_DIR):
        directory.mkdir(parents=True, exist_ok=True)
