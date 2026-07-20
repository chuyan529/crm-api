"""Password hashing and JWT token helpers."""
from __future__ import annotations

import bcrypt
from datetime import timedelta
from typing import Any

import jwt

from ..config import (
    ACCESS_TOKEN_TTL_MIN,
    JWT_ALGORITHM,
    REFRESH_TOKEN_TTL_DAYS,
    SECRET_KEY,
)
from ..utils.soft_delete import now as utcnow


def hash_password(password: str) -> str:
    """Return a bcrypt hash of ``password`` (truncated to 72 bytes)."""
    pw = password.encode("utf-8")[:72]
    return bcrypt.hashpw(pw, bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    """Verify ``password`` against a stored bcrypt ``hashed`` value.

    Only bcrypt hashes are accepted. Legacy plaintext rows must be migrated.
    """
    if not hashed or not hashed.startswith("$2"):
        return False
    try:
        return bcrypt.checkpw(password.encode("utf-8")[:72], hashed.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def _create_token(subject: str | int, token_type: str, expires_delta: timedelta) -> str:
    now = utcnow()
    payload: dict[str, Any] = {
        "sub": str(subject),
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=JWT_ALGORITHM)


def create_access_token(subject: str | int) -> str:
    return _create_token(subject, "access", timedelta(minutes=ACCESS_TOKEN_TTL_MIN))


def create_refresh_token(subject: str | int) -> str:
    return _create_token(subject, "refresh", timedelta(days=REFRESH_TOKEN_TTL_DAYS))


def decode_token(token: str, expected_type: str | None = None) -> dict[str, Any]:
    """Decode and validate a JWT. Raises ``jwt.PyJWTError`` on failure."""
    payload = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])
    if expected_type is not None and payload.get("type") != expected_type:
        raise jwt.InvalidTokenError("Unexpected token type")
    return payload
