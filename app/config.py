"""Application configuration.

Loads database connection settings from environment variables / .env file.
"""
from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "chuyan_crm")

# SQLAlchemy async DSN. aiomysql is used as the async driver.
DATABASE_URL = (
    f"mysql+aiomysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    f"?charset=utf8mb4"
)

API_V1_PREFIX = "/api/v1"

# Comma-separated list of allowed CORS origins (no spaces around commas).
CORS_ORIGINS = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    if o.strip()
]

PROJECT_NAME = "CRM API"
VERSION = "1.0.0"

# ---- Auth / JWT ----
# Generate a strong secret, e.g. `python -c "import secrets;print(secrets.token_urlsafe(48))"`.
# A non-empty secret is mandatory; refuse to start with an insecure/default key.
SECRET_KEY = os.getenv("SECRET_KEY", "")
if not SECRET_KEY:
    raise RuntimeError(
        "SECRET_KEY is not set. JWT signing is insecure; set SECRET_KEY "
        "in the environment before starting the application."
    )
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_TTL_MIN = int(os.getenv("ACCESS_TOKEN_TTL_MIN", "480"))  # 8 hours
REFRESH_TOKEN_TTL_DAYS = int(os.getenv("REFRESH_TOKEN_TTL_DAYS", "7"))
BCRYPT_SCHEME = "bcrypt"
