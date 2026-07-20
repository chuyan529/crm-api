"""Pagination and sorting dependencies for List endpoints."""
from __future__ import annotations

from typing import Optional

from fastapi import HTTPException, Query
from starlette.status import HTTP_400_BAD_REQUEST


class Pagination:
    """Parsed skip/limit pagination parameters."""

    def __init__(self, skip: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=500)):
        self.skip = skip
        self.limit = limit


def pagination_params(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(50, ge=1, le=500, description="Max records to return"),
) -> Pagination:
    return Pagination(skip=skip, limit=limit)


class SortParams:
    """Sort parameters with safety check against the allowed columns."""

    def __init__(
        self,
        sort_by: Optional[str],
        order: str = Query("desc", pattern="^(asc|desc)$"),
        allowed: Optional[set[str]] = None,
        default: str = "create",
    ) -> None:
        if sort_by is None:
            sort_by = default
        if allowed is not None and sort_by not in allowed:
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST,
                detail=f"Cannot sort by '{sort_by}'. Allowed: {sorted(allowed)}",
            )
        self.sort_by = sort_by
        self.order = order


def make_sort_params(*allowed: str, default: str = "create"):
    """Factory producing a dependency that validates the sort column.

    Column names are passed as ``<table>_<field>`` prefixes are stripped to
    the original DB column names inside routers. Here we accept DB column
    names directly.
    """

    allowed_set = set(allowed) if allowed else None

    def dependency(
        sort_by: Optional[str] = Query(None, description="Column to sort by"),
        order: str = Query("desc", pattern="^(asc|desc)$"),
    ) -> SortParams:
        return SortParams(sort_by, order, allowed_set, default)

    return dependency
