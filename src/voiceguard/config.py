
import os
from pathlib import Path

from dotenv import load_dotenv


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]


# Load local environment variables from .env
load_dotenv(PROJECT_ROOT / ".env")


# Database configuration
DATABASE_PATH = PROJECT_ROOT / "voiceguard.db"

DATABASE_URL = (
    os.getenv("VOICEGUARD_DATABASE_URL")
    or f"sqlite:///{DATABASE_PATH.as_posix()}"
)


# CORS configuration
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "VOICEGUARD_ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]


# Request size limit: 1 MB
MAX_REQUEST_SIZE = int(
    os.getenv("VOICEGUARD_MAX_REQUEST_SIZE", "1048576")
)
