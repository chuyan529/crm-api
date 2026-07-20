"""Followup resource router."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies.database import get_db
from ..dependencies.pagination import pagination_params, make_sort_params
from ..crud import followup_crud
from ..models import Followup
from ..schemas.common import Page
from ..schemas.followups import FOLLOWUP_SORTABLE, FollowupCreate, FollowupOut, FollowupUpdate
from .helpers import build_list_response

router = APIRouter(prefix="/followups", tags=["followups"])

sort_dep = make_sort_params(*FOLLOWUP_SORTABLE)


@router.get("", response_model=Page[FollowupOut])
async def list_followups(
    db: AsyncSession = Depends(get_db),
    page=Depends(pagination_params),
    sort=Depends(sort_dep),
    followup_client_id: Optional[int] = Query(None),
    followup_user_id: Optional[int] = Query(None),
):
    filters = [
        (Followup.followup_client_id, followup_client_id),
        (Followup.followup_user_id, followup_user_id),
    ]
    total, items = await followup_crud.list(
        db, page.skip, page.limit, sort.sort_by, sort.order, filters
    )
    return build_list_response(items, total, page)


@router.get("/{followup_id}", response_model=FollowupOut)
async def get_followup(followup_id: int, db: AsyncSession = Depends(get_db)):
    return await followup_crud.get(db, followup_id)


@router.post("", response_model=FollowupOut, status_code=201)
async def create_followup(payload: FollowupCreate, db: AsyncSession = Depends(get_db)):
    return await followup_crud.create(db, payload.model_dump())


@router.put("/{followup_id}", response_model=FollowupOut)
async def update_followup(
    followup_id: int, payload: FollowupUpdate, db: AsyncSession = Depends(get_db)
):
    return await followup_crud.update(
        db, followup_id, payload.model_dump(exclude_unset=True)
    )


@router.delete("/{followup_id}", status_code=204)
async def delete_followup(followup_id: int, db: AsyncSession = Depends(get_db)):
    await followup_crud.delete(db, followup_id)
