"""User resource router."""
from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..crud import user_crud
from ..models import User
from ..routers.helpers import make_router
from ..schemas.users import USER_SORTABLE, UserCreate, UserOut, UserUpdate
from ..utils.errors import BadRequestError


async def _ensure_unique_username(payload: UserCreate, db: AsyncSession) -> None:
    exists = (
        await db.execute(
            select(func.count()).where(
                User.user_username == payload.user_username,
                User.user_deleted == "N",
            )
        )
    ).scalar_one() > 0
    if exists:
        raise BadRequestError("user_username already exists")


router = make_router(
    "/users",
    user_crud,
    create_schema=UserCreate,
    update_schema=UserUpdate,
    out_schema=UserOut,
    sortable=USER_SORTABLE,
    pk_name="user_id",
    pre_create=_ensure_unique_username,
)
