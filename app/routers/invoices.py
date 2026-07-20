"""Invoice resource router (with nested invoice items)."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies.database import get_db
from ..dependencies.pagination import pagination_params, make_sort_params
from ..crud import invoice_item_crud
from ..crud.documents import invoice_doc_crud
from ..models import Invoice
from ..schemas.common import Page
from ..schemas.invoices import (
    INVOICE_SORTABLE,
    InvoiceCreate,
    InvoiceItemCreate,
    InvoiceItemOut,
    InvoiceItemUpdate,
    InvoiceOut,
    InvoiceUpdate,
)
from ..utils.errors import NotFoundError
from .helpers import build_list_response

router = APIRouter(prefix="/invoices", tags=["invoices"])

sort_dep = make_sort_params(*INVOICE_SORTABLE)


@router.get("", response_model=Page[InvoiceOut])
async def list_invoices(
    db: AsyncSession = Depends(get_db),
    page=Depends(pagination_params),
    sort=Depends(sort_dep),
    invoice_client_id: Optional[int] = Query(None),
    invoice_completed: Optional[str] = Query(None, pattern="^(Y|N)$"),
):
    filters = [
        (Invoice.invoice_client_id, invoice_client_id),
        (Invoice.invoice_completed, invoice_completed),
    ]
    total, items = await invoice_doc_crud.list(
        db, page.skip, page.limit, sort.sort_by, sort.order, filters
    )
    return build_list_response(items, total, page)


@router.get("/{invoice_id}", response_model=InvoiceOut)
async def get_invoice(invoice_id: int, db: AsyncSession = Depends(get_db)):
    return await invoice_doc_crud.get(db, invoice_id)


@router.post("", response_model=InvoiceOut, status_code=201)
async def create_invoice(payload: InvoiceCreate, db: AsyncSession = Depends(get_db)):
    header = payload.model_dump(exclude={"items"})
    items = payload.items or []
    return await invoice_doc_crud.create_with_items(
        db, header, [it.model_dump() for it in items]
    )


@router.put("/{invoice_id}", response_model=InvoiceOut)
async def update_invoice(
    invoice_id: int, payload: InvoiceUpdate, db: AsyncSession = Depends(get_db)
):
    return await invoice_doc_crud.update(
        db, invoice_id, payload.model_dump(exclude_unset=True)
    )


@router.delete("/{invoice_id}", status_code=204)
async def delete_invoice(
    invoice_id: int, delete_reason: str = "", db: AsyncSession = Depends(get_db)
):
    await invoice_doc_crud.delete(db, invoice_id, delete_reason)


# ---- Nested invoice items ----


@router.get("/{invoice_id}/items", response_model=list[InvoiceItemOut])
async def list_invoice_items(invoice_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(invoice_item_crud.model).where(
            invoice_item_crud.model.invoiceitem_invoice_id == invoice_id
        )
    )
    return list(result.scalars().all())


@router.post("/{invoice_id}/items", response_model=InvoiceItemOut, status_code=201)
async def create_invoice_item(
    invoice_id: int, payload: InvoiceItemCreate, db: AsyncSession = Depends(get_db)
):
    await invoice_doc_crud.get(db, invoice_id)  # ensure parent exists
    data = payload.model_dump()
    data["invoiceitem_invoice_id"] = invoice_id
    return await invoice_item_crud.create(db, data)


@router.put("/{invoice_id}/items/{item_id}", response_model=InvoiceItemOut)
async def update_invoice_item(
    invoice_id: int,
    item_id: int,
    payload: InvoiceItemUpdate,
    db: AsyncSession = Depends(get_db),
):
    item = await invoice_item_crud.get(db, item_id)
    if item.invoiceitem_invoice_id != invoice_id:
        raise NotFoundError("InvoiceItem")
    return await invoice_item_crud.update(
        db, item_id, payload.model_dump(exclude_unset=True)
    )


@router.delete("/{invoice_id}/items/{item_id}", status_code=204)
async def delete_invoice_item(
    invoice_id: int, item_id: int, db: AsyncSession = Depends(get_db)
):
    item = await invoice_item_crud.get(db, item_id)
    if item.invoiceitem_invoice_id != invoice_id:
        raise NotFoundError("InvoiceItem")
    await invoice_item_crud.delete(db, item_id)
