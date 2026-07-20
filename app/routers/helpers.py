"""Shared helpers for routers."""
from __future__ import annotations

from typing import Any, Sequence

from ..schemas.common import Page


def build_list_response(
    items: Sequence[Any], total: int, page: Any
) -> Page:
    """Wrap a list of ORM objects into the standard paginated envelope."""
    return Page(
        total=total,
        skip=page.skip,
        limit=page.limit,
        items=[item for item in items],
    )
