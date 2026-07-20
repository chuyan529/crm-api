"""Invoice resource router (with nested invoice items)."""
from __future__ import annotations

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..crud import invoice_item_crud
from ..crud.documents import invoice_doc_crud
from ..dependencies.database import get_db
from ..models import Invoice
from ..routers.helpers import FilterSpec, child_owns_parent, make_router
from ..schemas.invoices import (
    INVOICE_SORTABLE,
    InvoiceCreate,
    InvoiceItemCreate,
    InvoiceItemOut,
    InvoiceItemUpdate,
    InvoiceOut,
    InvoiceUpdate,
)


async def create_invoice(payload: InvoiceCreate, db: AsyncSession = Depends(get_db)):
    header = payload.model_dump(exclude={"items"})
    items = [it.model_dump() for it in (payload.items or [])]
    return await invoice_doc_crud.create_with_items(db, header, items)


router = make_router(
    "/invoices",
    invoice_doc_crud,
    create_schema=InvoiceCreate,
    update_schema=InvoiceUpdate,
    out_schema=InvoiceOut,
    sortable=INVOICE_SORTABLE,
    pk_name="invoice_id",
    create_endpoint=create_invoice,
    filters=[
        FilterSpec(Invoice.invoice_client_id, "invoice_client_id"),
        FilterSpec(Invoice.invoice_completed, "invoice_completed", str),
    ],
)


# ---- Nested invoice items ----

_ensure_item_parent = child_owns_parent(
    invoice_item_crud, "invoiceitem_invoice_id", "InvoiceItem"
)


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
    await _ensure_item_parent(invoice_id, item_id, db)
    return await invoice_item_crud.update(
        db, item_id, payload.model_dump(exclude_unset=True)
    )


@router.delete("/{invoice_id}/items/{item_id}", status_code=204)
async def delete_invoice_item(
    invoice_id: int, item_id: int, db: AsyncSession = Depends(get_db)
):
    await _ensure_item_parent(invoice_id, item_id, db)
    await invoice_item_crud.delete(db, item_id)
