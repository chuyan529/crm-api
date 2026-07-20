"""Quotation resource router (with nested quotation items)."""
from __future__ import annotations

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.deps import get_current_user, require_permission
from ..crud import quotation_item_crud
from ..crud.documents import quotation_doc_crud
from ..dependencies.database import get_db
from ..models import Quotation, User
from ..routers.helpers import FilterSpec, child_owns_parent, make_router
from ..schemas.quotations import (
    QUOTATION_SORTABLE,
    QuotationCreate,
    QuotationItemCreate,
    QuotationItemOut,
    QuotationItemUpdate,
    QuotationOut,
    QuotationUpdate,
)


async def create_quotation(
    payload: QuotationCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_permission("quotation", "write")),
):
    header = payload.model_dump(exclude={"items"})
    items = [it.model_dump() for it in (payload.items or [])]
    return await quotation_doc_crud.create_with_items(db, header, items)


router = make_router(
    "/quotations",
    quotation_doc_crud,
    create_schema=QuotationCreate,
    update_schema=QuotationUpdate,
    out_schema=QuotationOut,
    sortable=QUOTATION_SORTABLE,
    pk_name="quotation_id",
    create_endpoint=create_quotation,
    filters=[
        FilterSpec(Quotation.quotation_client_id, "quotation_client_id"),
        FilterSpec(Quotation.quotation_confirmed, "quotation_confirmed", str),
    ],
    protected=True,
    audit=True,
    permission_write=("quotation", "write"),
)


# ---- Nested quotation items ----


@router.get("/{quotation_id}/items", response_model=list[QuotationItemOut])
async def list_quotation_items(
    quotation_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(quotation_item_crud.model).where(
            quotation_item_crud.model.quotationitem_quotation_id == quotation_id
        )
    )
    return list(result.scalars().all())


@router.post("/{quotation_id}/items", response_model=QuotationItemOut, status_code=201)
async def create_quotation_item(
    quotation_id: int,
    payload: QuotationItemCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_permission("quotation", "write")),
):
    await quotation_doc_crud.get(db, quotation_id)  # ensure parent exists
    data = payload.model_dump()
    data["quotationitem_quotation_id"] = quotation_id
    return await quotation_item_crud.create(db, data)


_ensure_item_parent = child_owns_parent(
    quotation_item_crud, "quotationitem_quotation_id", "QuotationItem"
)


@router.put("/{quotation_id}/items/{item_id}", response_model=QuotationItemOut)
async def update_quotation_item(
    quotation_id: int,
    item_id: int,
    payload: QuotationItemUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_permission("quotation", "write")),
):
    await _ensure_item_parent(quotation_id, item_id, db)
    return await quotation_item_crud.update(
        db, item_id, payload.model_dump(exclude_unset=True)
    )


@router.delete("/{quotation_id}/items/{item_id}", status_code=204)
async def delete_quotation_item(
    quotation_id: int,
    item_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_permission("quotation", "write")),
):
    await _ensure_item_parent(quotation_id, item_id, db)
    await quotation_item_crud.delete(db, item_id)
