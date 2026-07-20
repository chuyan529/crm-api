"""Client resource router."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies.database import get_db
from ..dependencies.pagination import pagination_params, make_sort_params
from ..crud import client_crud
from ..schemas.clients import CLIENT_SORTABLE, ClientCreate, ClientOut, ClientUpdate
from ..schemas.common import Page
from .helpers import build_list_response

router = APIRouter(prefix="/clients", tags=["clients"])

sort_dep = make_sort_params(*CLIENT_SORTABLE)


@router.get("", response_model=Page[ClientOut])
async def list_clients(
    db: AsyncSession = Depends(get_db),
    page=Depends(pagination_params),
    sort=Depends(sort_dep),
    client_user_id: Optional[int] = Query(None),
):
    filters = [(client_crud.model.client_user_id, client_user_id)]
    total, items = await client_crud.list(
        db, page.skip, page.limit, sort.sort_by, sort.order, filters
    )
    return build_list_response(items, total, page)


@router.get("/{client_id}", response_model=ClientOut)
async def get_client(client_id: int, db: AsyncSession = Depends(get_db)):
    return await client_crud.get(db, client_id)


@router.post("", response_model=ClientOut, status_code=201)
async def create_client(payload: ClientCreate, db: AsyncSession = Depends(get_db)):
    return await client_crud.create(db, payload.model_dump())


@router.put("/{client_id}", response_model=ClientOut)
async def update_client(
    client_id: int, payload: ClientUpdate, db: AsyncSession = Depends(get_db)
):
    return await client_crud.update(
        db, client_id, payload.model_dump(exclude_unset=True)
    )


@router.delete("/{client_id}", status_code=204)
async def delete_client(
    client_id: int, delete_reason: str = "", db: AsyncSession = Depends(get_db)
):
    await client_crud.delete(db, client_id, delete_reason)
