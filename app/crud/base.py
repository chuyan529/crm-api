"""Generic CRUD helpers shared across resources.

A single :class:`CRUD` instance is created per model. It implements the
common list / get / create / update / soft-delete operations so that the
routers stay thin. Soft-deletable models get a soft delete; non-deletable
models (``log``) only expose read operations.
"""
from __future__ import annotations

from typing import Any, Optional, Sequence, Type, TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapper

from ..dependencies.database import Base
from ..utils.soft_delete import is_soft_deletable, now, soft_delete
from ..utils.errors import NotFoundError

M = TypeVar("M", bound=Base)


class CRUD:
    def __init__(self, model: Type[M]) -> None:
        self.model = model
        self.mapper: Mapper = model.__mapper__
        self.pk = list(self.mapper.primary_key)[0]
        self.table = self.mapper.mapped_table
        self.deleted_col = self.table.c.get(f"{self.table.name}_deleted")
        self.create_col = self.table.c.get(f"{self.table.name}_create")
        self.modify_col = self.table.c.get(f"{self.table.name}_modify")

    @property
    def resource_name(self) -> str:
        return self.model.__name__

    def _not_deleted_filter(self):
        if self.deleted_col is not None:
            return self.deleted_col == "N"
        return None

    async def get(self, db: AsyncSession, pk_value: int) -> M:
        stmt = select(self.model).where(self.pk == pk_value)
        f = self._not_deleted_filter()
        if f is not None:
            stmt = stmt.where(f)
        obj = (await db.execute(stmt)).scalar_one_or_none()
        if obj is None:
            raise NotFoundError(self.resource_name)
        return obj

    async def list(
        self,
        db: AsyncSession,
        skip: int,
        limit: int,
        sort_by: str,
        order: str,
        extra_filters: Optional[Sequence[tuple[Any, Any]]] = None,
    ) -> tuple[int, list[M]]:
        conditions = []
        f = self._not_deleted_filter()
        if f is not None:
            conditions.append(f)
        if extra_filters:
            for col, value in extra_filters:
                if value is not None:
                    conditions.append(col == value)

        base = select(self.model)
        if conditions:
            base = base.where(*conditions)

        total = (
            await db.execute(
                select(func.count()).select_from(base.subquery())
            )
        ).scalar_one()

        sort_col = getattr(self.model, sort_by)
        order_stmt = sort_col.desc() if order == "desc" else sort_col.asc()
        stmt = base.order_by(order_stmt).offset(skip).limit(limit)
        items = list((await db.execute(stmt)).scalars().all())
        return total, items

    async def create(self, db: AsyncSession, data: dict[str, Any]) -> M:
        payload = dict(data)
        if self.create_col is not None:
            payload.setdefault(self.create_col.name, now())
        if self.modify_col is not None:
            payload.setdefault(self.modify_col.name, now())
        obj = self.model(**payload)
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def update(self, db: AsyncSession, pk_value: int, data: dict[str, Any]) -> M:
        obj = await self.get(db, pk_value)
        for key, value in data.items():
            if value is not None:
                setattr(obj, key, value)
        if self.modify_col is not None:
            setattr(obj, self.modify_col.name, now())
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def delete(
        self, db: AsyncSession, pk_value: int, delete_reason: str = ""
    ) -> None:
        if not is_soft_deletable(self.model):
            # No soft-delete column (e.g. document line items): hard delete.
            obj = await self.get(db, pk_value)
            await db.delete(obj)
            await db.commit()
            return
        rowcount = await soft_delete(db, self.model, pk_value, delete_reason)
        if rowcount == 0:
            raise NotFoundError(self.resource_name)
