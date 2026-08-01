import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "raw"
WIKI_DIR = ROOT / "wiki"
DATA_DIR = ROOT / "data"

load_dotenv(ROOT / ".env")

MAX_FILE_SIZE_MB = 10
VALID_URL_SCHEMES = {"http", "https"}

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
SIMILARITY_THRESHOLD = 0.75
MAX_LINKS_PER_NOTE = 5
LLM_MODEL = "llama-3.1-8b-instant"
PARA_FOLDERS = ["Projects", "Areas", "Resources", "Archives"]


def require_groq_api_key() -> str:
    if not GROQ_API_KEY:
        raise EnvironmentError(
            "Missing GROQ_API_KEY in environment. Copy .env.example to .env and set GROQ_API_KEY."
        )
    return GROQ_API_KEY


def ensure_dirs() -> None:
    for directory in (RAW_DIR, WIKI_DIR, DATA_DIR):
        directory.mkdir(parents=True, exist_ok=True)
