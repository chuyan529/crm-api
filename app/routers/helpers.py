"""Shared helpers and a generic CRUD router factory for routers."""
from __future__ import annotations

import inspect
from collections.abc import Callable, Sequence
from typing import Any, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies.database import get_db
from ..dependencies.pagination import Pagination, pagination_params, make_sort_params
from ..schemas.common import Page
from ..utils.errors import NotFoundError


def build_list_response(items: Sequence[Any], total: int, page: Pagination) -> Page:
    """Wrap a list of ORM objects into the standard paginated envelope."""
    return Page(total=total, skip=page.skip, limit=page.limit, items=list(items))


class FilterSpec:
    """Declarative description of one optional list-filter query parameter."""

    def __init__(self, column: Any, query_name: str, kind: type = int):
        self.column = column
        self.query_name = query_name
        self.kind = kind


def _make_filter_dependency(specs: list[FilterSpec]) -> Callable:
    """Build a dependency exposing ``specs`` as optional query params.

    Returns a ``(column, value)`` list for the filters that were provided.
    """

    async def resolver(**values: Any) -> Optional[list[tuple[Any, Any]]]:
        return [(s.column, values[s.query_name]) for s in specs] or None

    resolver.__signature__ = inspect.Signature(  # type: ignore[attr-defined]
        [
            inspect.Parameter(
                s.query_name,
                inspect.Parameter.POSITIONAL_OR_KEYWORD,
                default=Query(None),
                annotation=Optional[s.kind],
            )
            for s in specs
        ]
    )
    return resolver


def make_router(
    prefix: str,
    crud: Any,
    *,
    create_schema: type,
    update_schema: type,
    out_schema: type,
    sortable: set[str],
    pk_name: str,
    tag: Optional[str] = None,
    filters: Optional[list[FilterSpec]] = None,
    can_delete: bool = True,
    pre_create: Optional[Callable[[Any, AsyncSession], Any]] = None,
    create_endpoint: Optional[Callable] = None,
) -> APIRouter:
    """Generate standard list/get/create/update(/delete) endpoints.

    Eliminates the repetitive CRUD boilerplate shared by every resource
    router while preserving the original paths, status codes and behaviour.

    ``create_endpoint`` lets callers supply a custom POST handler (e.g. for
    documents that persist nested children). It is registered as the POST
    handler in place of the generic one.
    """
    router = APIRouter(prefix=prefix, tags=[tag or prefix.strip("/")])
    # Default sort uses the primary-key column (full DB name) so it is valid.
    sort_dep = make_sort_params(*sortable, default=crud.pk.name)
    id_path = f"/{{{pk_name}}}"
    filter_dependency = _make_filter_dependency(filters) if filters else None

    @router.get("", response_model=Page[out_schema])
    async def list_items(
        db: AsyncSession = Depends(get_db),
        page: Pagination = Depends(pagination_params),
        sort=Depends(sort_dep),
        built_filters: Optional[list[tuple[Any, Any]]] = Depends(filter_dependency)
        if filter_dependency
        else None,
    ):
        total, items = await crud.list(
            db, page.skip, page.limit, sort.sort_by, sort.order, built_filters
        )
        return build_list_response(items, total, page)

    @router.get(id_path, response_model=out_schema)
    async def get_item(db: AsyncSession = Depends(get_db), **kwargs: Any):
        return await crud.get(db, kwargs[pk_name])

    if create_endpoint is not None:
        # Register the caller-supplied handler as POST (it must not already be
        # decorated with @router.post by the caller).
        create_item = router.post(
            "", response_model=out_schema, status_code=201
        )(create_endpoint)
    else:

        @router.post("", response_model=out_schema, status_code=201)
        async def create_item(body: create_schema, db: AsyncSession = Depends(get_db)):
            if pre_create is not None:
                await pre_create(body, db)
            return await crud.create(db, body.model_dump())

    @router.put(id_path, response_model=out_schema)
    async def update_item(body: update_schema, db: AsyncSession = Depends(get_db), **kwargs: Any):
        return await crud.update(
            db, kwargs[pk_name], body.model_dump(exclude_unset=True)
        )

    if can_delete:

        @router.delete(id_path, status_code=204)
        async def delete_item(
            delete_reason: str = "", db: AsyncSession = Depends(get_db), **kwargs: Any
        ):
            await crud.delete(db, kwargs[pk_name], delete_reason)

    # Bind the concrete schema classes so FastAPI/Pydantic resolve them
    # (the closures reference the runtime ``create_schema``/``update_schema``).
    if create_endpoint is None:
        create_item.__annotations__["body"] = create_schema
    update_item.__annotations__["body"] = update_schema

    # Stamp a clean signature on the id-bearing endpoints so FastAPI binds the
    # path variable ``pk_name`` correctly and does not leak ``**kwargs``.
    id_endpoints = (get_item, update_item, delete_item) if can_delete else (get_item, update_item)
    for ep in id_endpoints:
        real = inspect.signature(ep)
        params = [p for p in real.parameters.values() if p.name != "kwargs"]
        pk_param = inspect.Parameter(
            pk_name, inspect.Parameter.POSITIONAL_OR_KEYWORD, annotation=int
        )
        # Place the path id first so non-default arg ordering always holds.
        params = [pk_param] + params
        ep.__signature__ = inspect.Signature(params)  # type: ignore[attr-defined]
    return router


def child_owns_parent(child_crud: Any, fk_attr: str, resource: str):
    """Guard ensuring a child row belongs to the requested parent id."""

    async def _check(parent_id: int, child_id: int, db: AsyncSession) -> None:
        child = await child_crud.get(db, child_id)
        if getattr(child, fk_attr) != parent_id:
            raise NotFoundError(resource)

    return _check
