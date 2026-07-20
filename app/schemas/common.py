"""Generic paginated list response envelope."""
from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    """Standard paginated response envelope for List endpoints."""

    total: int
    skip: int
    limit: int
    items: list[T]
