"""Log resource router (read-only)."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies.database import get_db
from ..dependencies.pagination import pagination_params, make_sort_params
from ..crud import log_crud
from ..models import Log
from ..schemas.common import Page
from ..schemas.rbac import LOG_SORTABLE, LogOut
from .helpers import build_list_response

router = APIRouter(prefix="/logs", tags=["logs"])

sort_dep = make_sort_params(*LOG_SORTABLE)


@router.get("", response_model=Page[LogOut])
async def list_logs(
    db: AsyncSession = Depends(get_db),
    page=Depends(pagination_params),
    sort=Depends(sort_dep),
    log_user_id: Optional[int] = Query(None),
):
    filters = [(Log.log_user_id, log_user_id)]
    total, items = await log_crud.list(
        db, page.skip, page.limit, sort.sort_by, sort.order, filters
    )
    return build_list_response(items, total, page)


@router.get("/{log_id}", response_model=LogOut)
async def get_log(log_id: int, db: AsyncSession = Depends(get_db)):
    return await log_crud.get(db, log_id)
