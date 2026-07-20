"""Shared helpers and a generic CRUD router factory for routers."""
from __future__ import annotations

import inspect
from collections.abc import Callable, Sequence
from typing import Any, Optional

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies.database import get_db
from ..dependencies.pagination import Pagination, pagination_params, make_sort_params
from ..models import Log, User
from ..schemas.common import Page
from ..utils.errors import NotFoundError
from ..core.deps import get_current_user, require_permission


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
    """Build a dependency exposing ``specs`` as optional query params."""

    async def resolver(**values: Any) -> Optional[list[tuple[Any, Any]]]:
        return [(s.column, values[s.query_name]) for s in specs] or None

    resolver.__signature__ = inspect.Signature(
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


async def write_audit_log(
    db: AsyncSession,
    user: User,
    request: Request,
    action: str,
    record_id: Optional[int],
) -> None:
    """Append an audit row to the ``log`` table."""
    perm_class, perm_action = getattr(request.state, "permission", (None, None))
    ip = request.client.host if request.client else ""
    db.add(
        Log(
            log_user_id=user.user_id,
            log_ip=ip,
            log_path=request.url.path,
            log_permissionclass=perm_class or "",
            log_permissionaction=perm_action or action,
            log_recordid=record_id or 0,
            log_sql="",
        )
    )
    await db.commit()


def child_owns_parent(crud: Any, fk_column: str, resource: str) -> Callable:
    """Return a guard that ensures ``parent_id`` owns the child row."""

    async def _check(parent_id: int, child_id: int, db: AsyncSession) -> None:
        conditions = [crud.pk == child_id, crud.model.__table__.c[fk_column] == parent_id]
        if crud.deleted_col is not None:
            conditions.append(crud.deleted_col == "N")
        obj = (
            await db.execute(select(crud.model).where(*conditions))
        ).scalar_one_or_none()
        if obj is None:
            raise NotFoundError(resource)

    return _check


def _build_deps(
    permission: Optional[tuple[str, str]], protected: bool
) -> list[Callable]:
    """Assemble the security dependencies for an endpoint."""
    deps: list[Callable] = [get_current_user] if protected else []
    if permission:
        deps.append(require_permission(*permission))
    return deps


def _apply_guards(
    router: APIRouter,
    path: str,
    methods: Optional[set[str]],
    deps: list[Callable],
) -> None:
    """Attach auth/RBAC guards to a route via FastAPI ``dependencies``.

    Running guards as route-level dependencies (instead of injecting them as
    handler parameters) means handlers need no ``user`` argument while the
    guards still execute and populate ``request.state``.
    """
    if not deps:
        return
    new_deps = [Depends(d) for d in deps]
    for route in router.routes:
        if getattr(route, "path", None) != path:
            continue
        if methods and hasattr(route, "methods") and not (set(route.methods) & methods):
            continue
        route.dependencies = list(getattr(route, "dependencies", [])) + new_deps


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
    can_create: bool = True,
    can_update: bool = True,
    can_delete: bool = True,
    pre_create: Optional[Callable[[Any, AsyncSession], Any]] = None,
    pre_update: Optional[Callable[[Any, AsyncSession, int], Any]] = None,
    create_endpoint: Optional[Callable] = None,
    protected: bool = False,
    audit: bool = False,
    permission_read: Optional[tuple[str, str]] = None,
    permission_write: Optional[tuple[str, str]] = None,
) -> APIRouter:
    """Generate standard list/get/create/update(/delete) endpoints."""
    router = APIRouter(prefix=prefix, tags=[tag or prefix.strip("/")])
    sort_dep = make_sort_params(*sortable, default=crud.pk.name)
    id_path = f"/{{{pk_name}}}"
    filter_dependency = _make_filter_dependency(filters) if filters else None

    read_deps = _build_deps(permission_read, protected) if protected else []
    write_deps = _build_deps(permission_write, protected) if protected else []

    async def _maybe_audit(db, request, action, record_id) -> None:
        user = getattr(request.state, "user", None)
        if audit and user is not None:
            await write_audit_log(db, user, request, action, record_id)

    @router.get("", response_model=Page[out_schema])
    async def list_items(
        request: Request,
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
    async def get_item(
        request: Request,
        db: AsyncSession = Depends(get_db),
        pk_value: int = 0,
    ):
        return await crud.get(db, pk_value)

    if create_endpoint is not None:
        create_item = router.post("", response_model=out_schema, status_code=201)(
            create_endpoint
        )
    elif can_create:

        @router.post("", response_model=out_schema, status_code=201)
        async def create_item(
            request: Request,
            body: create_schema,
            db: AsyncSession = Depends(get_db),
        ):
            if pre_create is not None:
                await pre_create(body, db)
            obj = await crud.create(db, body.model_dump())
            await _maybe_audit(db, request, "create", getattr(obj, crud.pk.name))
            return obj

    if can_update:
        @router.put(id_path, response_model=out_schema)
        async def update_item(
            request: Request,
            body: update_schema,
            db: AsyncSession = Depends(get_db),
            pk_value: int = 0,
        ):
            if pre_update is not None:
                await pre_update(body, db, pk_value)
            obj = await crud.update(db, pk_value, body.model_dump(exclude_unset=True))
            await _maybe_audit(db, request, "update", pk_value)
            return obj
    else:
        async def update_item(request: Request, pk_value: int = 0):
            raise NotImplementedError

    if can_delete:
        @router.delete(id_path, status_code=204)
        async def delete_item(
            request: Request,
            db: AsyncSession = Depends(get_db),
            pk_value: int = 0,
        ):
            await crud.delete(db, pk_value)
            await _maybe_audit(db, request, "delete", pk_value)
    else:
        async def delete_item(request: Request, pk_value: int = 0):
            raise NotImplementedError

    # Bind the concrete schema classes so FastAPI/Pydantic resolve them.
    if create_endpoint is None and can_create:
        create_item.__annotations__["body"] = create_schema
    update_item.__annotations__["body"] = update_schema

    # Apply auth/RBAC guards as route dependencies (no handler params needed).
    if read_deps:
        _apply_guards(router, id_path, {"GET"}, read_deps)
        _apply_guards(router, "", {"GET"}, read_deps)
    if write_deps:
        if create_endpoint is None and can_create:
            _apply_guards(router, "", {"POST"}, write_deps)
        if can_update:
            _apply_guards(router, id_path, {"PUT"}, write_deps)
        if can_delete:
            _apply_guards(router, id_path, {"DELETE"}, write_deps)
    return router