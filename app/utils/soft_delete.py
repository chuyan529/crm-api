"""Shared utilities for soft-delete handling and timestamp management."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapper

from ..models import Base


def now() -> datetime:
    """Return current UTC datetime used for *_create / *_modify fields.

    MySQL ``DATETIME`` columns are timezone-naive, so we return naive UTC to
    avoid offset-aware/naive comparison errors.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)


async def soft_delete(
    db: AsyncSession, model: type[Base], pk_value: int, delete_reason: str = ""
) -> int:
    """Perform a soft delete by setting ``<table>_deleted = 'Y'``.

    Returns the number of rows affected.
    """
    mapper: Mapper = model.__mapper__
    table = mapper.mapped_table
    pk_col = list(table.primary_key.columns)[0]
    deleted_col = table.c[f"{table.name}_deleted"]
    modify_col = table.c.get(f"{table.name}_modify")
    reason_col = table.c.get(f"{table.name}_deletereason")

    values = {deleted_col: "Y"}
    if modify_col is not None:
        values[modify_col] = now()
    if delete_reason and reason_col is not None:
        values[reason_col] = delete_reason

    stmt = update(model).where(pk_col == pk_value).values(values)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount


def is_soft_deletable(model: type[Base]) -> bool:
    """Whether a model supports soft delete (has ``<table>_deleted``)."""
    return f"{model.__tablename__}_deleted" in model.__table__.columns
