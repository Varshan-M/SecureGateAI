import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = os.getenv("ECOMMERCE_DATABASE_URL", f"sqlite:///{BASE_DIR / 'ecommerce.db'}")
SQLITE_DB_PATH = str(BASE_DIR / "ecommerce.db")

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY") or secrets.token_urlsafe(32)
DEV_SERVICE_TOKEN = os.getenv("DEV_SERVICE_TOKEN") or secrets.token_urlsafe(24)

DEBUG_MODE = os.getenv("DEBUG_MODE", "false").lower() == "true"
CORS_ALLOW_ORIGINS = os.getenv("CORS_ALLOW_ORIGINS", "http://localhost:5174").split(",")
