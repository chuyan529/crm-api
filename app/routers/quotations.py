"""Quotation resource router (with nested quotation items)."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies.database import get_db
from ..dependencies.pagination import pagination_params, make_sort_params
from ..crud import quotation_item_crud
from ..crud.documents import quotation_doc_crud
from ..models import Quotation
from ..schemas.common import Page
from ..schemas.quotations import (
    QUOTATION_SORTABLE,
    QuotationCreate,
    QuotationItemCreate,
    QuotationItemOut,
    QuotationItemUpdate,
    QuotationOut,
    QuotationUpdate,
)
from .helpers import build_list_response

router = APIRouter(prefix="/quotations", tags=["quotations"])

sort_dep = make_sort_params(*QUOTATION_SORTABLE)


@router.get("", response_model=Page[QuotationOut])
async def list_quotations(
    db: AsyncSession = Depends(get_db),
    page=Depends(pagination_params),
    sort=Depends(sort_dep),
    quotation_client_id: Optional[int] = Query(None),
    quotation_confirmed: Optional[str] = Query(None, pattern="^(Y|N)$"),
):
    filters = [
        (Quotation.quotation_client_id, quotation_client_id),
        (Quotation.quotation_confirmed, quotation_confirmed),
    ]
    total, items = await quotation_doc_crud.list(
        db, page.skip, page.limit, sort.sort_by, sort.order, filters
    )
    return build_list_response(items, total, page)


@router.get("/{quotation_id}", response_model=QuotationOut)
async def get_quotation(quotation_id: int, db: AsyncSession = Depends(get_db)):
    return await quotation_doc_crud.get(db, quotation_id)


@router.post("", response_model=QuotationOut, status_code=201)
async def create_quotation(payload: QuotationCreate, db: AsyncSession = Depends(get_db)):
    header = payload.model_dump(exclude={"items"})
    items = payload.items or []
    return await quotation_doc_crud.create_with_items(
        db, header, [it.model_dump() for it in items]
    )


@router.put("/{quotation_id}", response_model=QuotationOut)
async def update_quotation(
    quotation_id: int, payload: QuotationUpdate, db: AsyncSession = Depends(get_db)
):
    return await quotation_doc_crud.update(
        db, quotation_id, payload.model_dump(exclude_unset=True)
    )


@router.delete("/{quotation_id}", status_code=204)
async def delete_quotation(
    quotation_id: int, delete_reason: str = "", db: AsyncSession = Depends(get_db)
):
    await quotation_doc_crud.delete(db, quotation_id, delete_reason)


# ---- Nested quotation items ----


@router.get("/{quotation_id}/items", response_model=list[QuotationItemOut])
async def list_quotation_items(quotation_id: int, db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select

    result = await db.execute(
        select(quotation_item_crud.model).where(
            quotation_item_crud.model.quotationitem_quotation_id == quotation_id
        )
    )
    return list(result.scalars().all())


@router.post(
    "/{quotation_id}/items", response_model=QuotationItemOut, status_code=201
)
async def create_quotation_item(
    quotation_id: int, payload: QuotationItemCreate, db: AsyncSession = Depends(get_db)
):
    await quotation_doc_crud.get(db, quotation_id)  # ensure parent exists
    data = payload.model_dump()
    data["quotationitem_quotation_id"] = quotation_id
    return await quotation_item_crud.create(db, data)


@router.put("/{quotation_id}/items/{item_id}", response_model=QuotationItemOut)
async def update_quotation_item(
    quotation_id: int,
    item_id: int,
    payload: QuotationItemUpdate,
    db: AsyncSession = Depends(get_db),
):
    item = await quotation_item_crud.get(db, item_id)
    if item.quotationitem_quotation_id != quotation_id:
        from ..utils.errors import NotFoundError

        raise NotFoundError("QuotationItem")
    return await quotation_item_crud.update(
        db, item_id, payload.model_dump(exclude_unset=True)
    )


@router.delete("/{quotation_id}/items/{item_id}", status_code=204)
async def delete_quotation_item(
    quotation_id: int, item_id: int, db: AsyncSession = Depends(get_db)
):
    item = await quotation_item_crud.get(db, item_id)
    if item.quotationitem_quotation_id != quotation_id:
        from ..utils.errors import NotFoundError

        raise NotFoundError("QuotationItem")
    await quotation_item_crud.delete(db, item_id)
