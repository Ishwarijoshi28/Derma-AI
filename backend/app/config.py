import os
import secrets
import logging
from pathlib import Path
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Base backend directory
BACKEND_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BACKEND_DIR.parent

# Load environment variables
load_dotenv(ROOT_DIR / ".env")
load_dotenv(BACKEND_DIR / ".env")

# Database configuration: points strictly to original dermavision.db in project root
DB_PATH = ROOT_DIR / "dermavision.db"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH.as_posix()}")

# Secret Key for JWT (accept JWT_SECRET_KEY or JWT_SECRET; generate ephemeral CSPRNG secret if missing/placeholder)
_env_jwt_secret = (os.getenv("JWT_SECRET_KEY") or os.getenv("JWT_SECRET") or "").strip()
if len(_env_jwt_secret) < 16 or _env_jwt_secret.upper().startswith("CHANGE_ME"):
    logger.warning("JWT_SECRET_KEY not configured securely in environment; using ephemeral runtime key.")
    JWT_SECRET_KEY = secrets.token_urlsafe(32)
else:
    JWT_SECRET_KEY = _env_jwt_secret

JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

# Allowed CORS origins
_raw_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
ALLOWED_ORIGINS = [o.strip() for o in _raw_origins.split(",") if o.strip()]

# Uploads directory
UPLOADS_DIR = BACKEND_DIR / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
(UPLOADS_DIR / "scans").mkdir(parents=True, exist_ok=True)
(UPLOADS_DIR / "heatmaps").mkdir(parents=True, exist_ok=True)
(UPLOADS_DIR / "profiles").mkdir(parents=True, exist_ok=True)

# Groq API configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
