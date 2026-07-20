"""Authentication & authorization dependencies."""
from __future__ import annotations

from typing import Optional

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import JWT_ALGORITHM, SECRET_KEY
from ..dependencies.database import get_db
from ..models import Permission, Role, User, z_permission_role, z_role_user
from ..utils.errors import APIError
from .security import decode_token

bearer_scheme = HTTPBearer(auto_error=False)


def _unauthorized(detail: str = "Not authenticated") -> APIError:
    return APIError(status_code=401, code="UNAUTHORIZED", detail=detail)


async def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Validate the Bearer access token and return the active User."""
    if credentials is None or not credentials.credentials:
        raise _unauthorized()
    try:
        payload = decode_token(credentials.credentials, expected_type="access")
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise _unauthorized("Invalid or expired token")

    user = (await db.execute(select(User).where(User.user_id == user_id))).scalar_one_or_none()
    if user is None or user.user_deleted == "Y":
        raise _unauthorized("User not found or deactivated")
    request.state.user = user
    return user


def _unauthorized(detail: str = "Not authenticated") -> APIError:
    return APIError(status_code=401, code="UNAUTHORIZED", detail=detail)


async def _load_permissions(db: AsyncSession, user_id: int) -> set[tuple[str, str]]:
    """Load the set of (class, action) permissions granted to a user."""
    rows = (
        await db.execute(
            select(Permission.permission_class, Permission.permission_action)
            .join(
                z_permission_role,
                z_permission_role.c.z_permission_role_permission_id
                == Permission.permission_id,
            )
            .join(
                Role,
                Role.role_id == z_permission_role.c.z_permission_role_role_id,
            )
            .join(
                z_role_user,
                z_role_user.c.z_role_user_role_id == Role.role_id,
            )
            .where(
                z_role_user.c.z_role_user_user_id == user_id,
                Permission.permission_deleted == "N",
                Role.role_deleted == "N",
            )
        )
    ).all()
    return {(r.permission_class, r.permission_action) for r in rows}


def require_permission(permission_class: str, permission_action: str):
    """Dependency factory enforcing a (class, action) permission via roles.

    Permissions are loaded once per request and cached on ``request.state``.
    """

    async def _checker(
        request: Request,
        user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ) -> User:
        perms: set[tuple[str, str]] = getattr(request.state, "permissions", None)
        if perms is None:
            perms = await _load_permissions(db, user.user_id)
            request.state.permissions = perms
        if (permission_class, permission_action) not in perms:
            raise APIError(
                status_code=403,
                code="FORBIDDEN",
                detail=f"Missing permission: {permission_class}.{permission_action}",
            )
        request.state.permission = (permission_class, permission_action)
        return user

    return _checker
