"""User resource router."""
from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..crud import user_crud
from ..models import User
from ..routers.helpers import make_router
from ..schemas.users import USER_SORTABLE, UserCreate, UserOut, UserUpdate
from ..utils.errors import BadRequestError
from ..routers.helpers import FilterSpec, make_router


async def _ensure_unique_username_create(payload: UserCreate, db: AsyncSession) -> None:
    """Reject duplicate usernames on creation."""
    await _assert_username_free(payload.user_username, db)


async def _ensure_unique_username_update(
    payload: UserUpdate, db: AsyncSession, user_id: int
) -> None:
    """Reject duplicate usernames on update (ignoring the user itself)."""
    if payload.user_username is None:
        return
    await _assert_username_free(payload.user_username, db, exclude_id=user_id)


async def _assert_username_free(
    username: str, db: AsyncSession, exclude_id: int | None = None
) -> None:
    stmt = select(func.count()).where(
        User.user_username == username, User.user_deleted == "N"
    )
    if exclude_id is not None:
        stmt = stmt.where(User.user_id != exclude_id)
    if (await db.execute(stmt)).scalar_one() > 0:
        raise BadRequestError("user_username already exists")


router = make_router(
    "/users",
    user_crud,
    create_schema=UserCreate,
    update_schema=UserUpdate,
    out_schema=UserOut,
    sortable=USER_SORTABLE,
    pk_name="user_id",
    filters=[
        FilterSpec(User.user_name, "user_name", str, substring=True),
        FilterSpec(User.user_phone, "user_phone", str, substring=True),
        FilterSpec(User.user_email, "user_email", str, substring=True),
    ],
    pre_create=_ensure_unique_username_create,
    pre_update=_ensure_unique_username_update,
    protected=True,
    audit=True,
    permission_write=("user", "write"),
)
