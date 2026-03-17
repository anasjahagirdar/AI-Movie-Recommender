import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"

CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", str(BASE_DIR / "chroma_db"))
DEFAULT_DATASET = os.getenv("DEFAULT_DATASET", "hollywood")

HOLLYWOOD_CSV_PATH = os.getenv("HOLLYWOOD_CSV_PATH", str(BASE_DIR / "hollywood_movies.csv"))
BOLLYWOOD_CSV_PATH = os.getenv("BOLLYWOOD_CSV_PATH", str(BASE_DIR / "bollywood_movies.csv"))
MOVIES_CSV_PATH = os.getenv("MOVIES_CSV_PATH", HOLLYWOOD_CSV_PATH)

EMBEDDING_MODEL_OPENAI = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
EMBEDDING_MODEL_LOCAL = os.getenv("LOCAL_EMBEDDING_MODEL", "all-MiniLM-L6-v2")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "PASTE_YOUR_GEMINI_API_KEY_HERE")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

DEFAULT_BATCH_SIZE = int(os.getenv("BATCH_SIZE", "100"))
DEFAULT_RESULTS = int(os.getenv("DEFAULT_RESULTS", "12"))
CHAT_CONTEXT_RESULTS = int(os.getenv("CHAT_CONTEXT_RESULTS", "4"))

FLASK_HOST = os.getenv("FLASK_HOST", "127.0.0.1")
FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "0").lower() in {"1", "true", "yes"}
