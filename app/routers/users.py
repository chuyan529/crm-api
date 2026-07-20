"""User resource router."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies.database import get_db
from ..dependencies.pagination import pagination_params, make_sort_params
from ..crud import user_crud
from ..schemas.common import Page
from ..schemas.users import USER_SORTABLE, UserCreate, UserOut, UserUpdate
from ..utils.errors import BadRequestError
from .helpers import build_list_response

router = APIRouter(prefix="/users", tags=["users"])

sort_dep = make_sort_params(*USER_SORTABLE)


@router.get("", response_model=Page[UserOut])
async def list_users(
    db: AsyncSession = Depends(get_db),
    page=Depends(pagination_params),
    sort=Depends(sort_dep),
):
    total, items = await user_crud.list(
        db, page.skip, page.limit, sort.sort_by, sort.order
    )
    return build_list_response(items, total, page)


@router.get("/{user_id}", response_model=UserOut)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    return await user_crud.get(db, user_id)


@router.post("", response_model=UserOut, status_code=201)
async def create_user(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    data = payload.model_dump()
    if await _username_exists(db, data["user_username"]):
        raise BadRequestError("user_username already exists")
    return await user_crud.create(db, data)


@router.put("/{user_id}", response_model=UserOut)
async def update_user(
    user_id: int, payload: UserUpdate, db: AsyncSession = Depends(get_db)
):
    return await user_crud.update(db, user_id, payload.model_dump(exclude_unset=True))


@router.delete("/{user_id}", status_code=204)
async def delete_user(
    user_id: int,
    delete_reason: str = "",
    db: AsyncSession = Depends(get_db),
):
    await user_crud.delete(db, user_id, delete_reason)


async def _username_exists(db: AsyncSession, username: str) -> bool:
    from sqlalchemy import select, func
    from ..models import User

    stmt = select(func.count()).where(
        User.user_username == username, User.user_deleted == "N"
    )
    return (await db.execute(stmt)).scalar_one() > 0
