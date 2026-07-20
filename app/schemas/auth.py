"""Pydantic schemas for authentication endpoints."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field

from ..schemas.users import UserOut


class LoginRequest(BaseModel):
    user_username: str = Field(..., max_length=80)
    user_password: str = Field(..., max_length=80)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: Optional[UserOut] = None


class RefreshRequest(BaseModel):
    refresh_token: str = Field(..., min_length=1)
