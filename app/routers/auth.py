"""Authentication endpoints: login, refresh, logout, me."""
from __future__ import annotations

import hashlib
from datetime import timedelta

import jwt
from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import REFRESH_TOKEN_TTL_DAYS
from ..dependencies.database import get_db
from ..models import RefreshToken, User
from ..schemas.auth import LoginRequest, RefreshRequest, TokenResponse
from ..schemas.users import UserOut
from ..utils.errors import APIError, BadRequestError
from ..core.deps import get_current_user
from ..core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from ..utils.soft_delete import now as utcnow

router = APIRouter(prefix="/auth", tags=["auth"])


def _dt_now() -> datetime:
    # Naive UTC: the DB ``refresh_token_expires`` column has no timezone, so
    # comparisons must stay naive to avoid offset-aware/naive mismatches.
    return utcnow()


async def _store_refresh_token(db: AsyncSession, user_id: int, raw_token: str) -> None:
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    expires = _dt_now() + timedelta(days=REFRESH_TOKEN_TTL_DAYS)
    db.add(
        RefreshToken(
            refresh_token_user_id=user_id,
            refresh_token_hash=token_hash,
            refresh_token_expires=expires,
            refresh_token_revoked="N",
        )
    )
    await db.commit()


async def _revoke_refresh_token(db: AsyncSession, raw_token: str) -> None:
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    await db.execute(
        RefreshToken.__table__.update()
        .where(RefreshToken.refresh_token_hash == token_hash)
        .values(refresh_token_revoked="Y")
    )
    await db.commit()


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    user = (
        await db.execute(
            select(User).where(
                User.user_username == payload.user_username, User.user_deleted == "N"
            )
        )
    ).scalar_one_or_none()
    if user is None or not verify_password(payload.user_password, user.user_password_hash):
        raise APIError(status_code=401, code="UNAUTHORIZED", detail="Invalid username or password")

    access = create_access_token(user.user_id)
    refresh = create_refresh_token(user.user_id)
    user.user_login = "Y"
    db.add(user)
    await db.commit()
    await _store_refresh_token(db, user.user_id, refresh)
    return TokenResponse(access_token=access, refresh_token=refresh, user=user)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    try:
        jwt_payload = decode_token(payload.refresh_token, expected_type="refresh")
        user_id = int(jwt_payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise APIError(status_code=401, code="UNAUTHORIZED", detail="Invalid refresh token")

    token_hash = hashlib.sha256(payload.refresh_token.encode()).hexdigest()
    stored = (
        await db.execute(
            select(RefreshToken).where(
                RefreshToken.refresh_token_hash == token_hash,
                RefreshToken.refresh_token_user_id == user_id,
            )
        )
    ).scalar_one_or_none()
    if (
        stored is None
        or stored.refresh_token_revoked == "Y"
        or stored.refresh_token_expires < _dt_now()
    ):
        raise APIError(status_code=401, code="UNAUTHORIZED", detail="Refresh token revoked or expired")

    user = (
        await db.execute(select(User).where(User.user_id == user_id))
    ).scalar_one_or_none()
    if user is None or user.user_deleted == "Y":
        raise APIError(status_code=401, code="UNAUTHORIZED", detail="User not found")

    # Rotate: revoke the used refresh token, issue a fresh pair.
    stored.refresh_token_revoked = "Y"
    access = create_access_token(user.user_id)
    new_refresh = create_refresh_token(user.user_id)
    await db.commit()
    await _store_refresh_token(db, user.user_id, new_refresh)
    return TokenResponse(access_token=access, refresh_token=new_refresh, user=user)


@router.post("/logout", status_code=204)
async def logout(
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    auth = request.headers.get("Authorization", "")
    if auth.lower().startswith("bearer "):
        raw = auth[7:]
        try:
            decode_token(raw, expected_type="refresh")
            await _revoke_refresh_token(db, raw)
        except jwt.PyJWTError:
            pass  # access token; nothing to revoke server-side
    user.user_login = "N"
    db.add(user)
    await db.commit()


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)):
    return user
