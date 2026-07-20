"""CRUD for documents (quotation, invoice) with nested item handling."""
from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..models import Invoice, InvoiceItem, Quotation, QuotationItem
from .base import CRUD
from ..utils.errors import NotFoundError
from ..utils.soft_delete import now


class DocumentCRUD(CRUD):
    """CRUD for quotation / invoice that eagerly loads item children."""

    item_model: type
    fk_attr: str

    async def get(self, db: AsyncSession, pk_value: int):
        stmt = (
            select(self.model)
            .options(selectinload(self.item_attr))
            .where(self.pk == pk_value)
        )
        f = self._not_deleted_filter()
        if f is not None:
            stmt = stmt.where(f)
        obj = (await db.execute(stmt)).scalar_one_or_none()
        if obj is None:
            raise NotFoundError(self.resource_name)
        return obj

    async def create_with_items(
        self, db: AsyncSession, header: dict[str, Any], items: list[dict[str, Any]]
    ):
        obj = await self.create(db, header)
        created_items = []
        for it in items:
            it_data = dict(it)
            it_data[self.fk_attr] = getattr(obj, self.pk.name)
            created_items.append(self.item_model(**it_data))
        db.add_all(created_items)
        await db.commit()
        return await self.get(db, getattr(obj, self.pk.name))


class QuotationCRUD(DocumentCRUD):
    item_model = QuotationItem
    fk_attr = "quotationitem_quotation_id"

    @property
    def item_attr(self):
        return self.model.items


class InvoiceCRUD(DocumentCRUD):
    item_model = InvoiceItem
    fk_attr = "invoiceitem_invoice_id"

    @property
    def item_attr(self):
        return self.model.items


quotation_doc_crud = QuotationCRUD(Quotation)
invoice_doc_crud = InvoiceCRUD(Invoice)
