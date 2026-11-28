import os
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")
KNOWLEDGE_DIR = BACKEND_DIR / "knowledge_base"


def _flag(name: str) -> bool:
    return os.getenv(name, "true").strip().lower() in {"1", "true", "yes"}


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "").strip()
AI_ENABLED = _flag("KAZILENS_AI_ENABLED")
WEB_ENABLED = _flag("KAZILENS_WEB_ENABLED")
ALLOWED_ORIGINS = [o.strip() for o in os.getenv("KAZILENS_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o.strip()]
RATE_LIMIT_PER_MIN = int(os.getenv("KAZILENS_RATE_LIMIT_PER_MIN", "20"))
