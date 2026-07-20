"""Category, Type and Vendor resource routers (product taxonomy)."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies.database import get_db
from ..dependencies.pagination import pagination_params, make_sort_params
from ..crud import category_crud, type_crud, vendor_crud
from ..schemas.common import Page
from ..schemas.products import (
    CATEGORY_SORTABLE,
    CategoryCreate,
    CategoryOut,
    CategoryUpdate,
    TYPE_SORTABLE,
    TypeCreate,
    TypeOut,
    TypeUpdate,
    VENDOR_SORTABLE,
    VendorCreate,
    VendorOut,
    VendorUpdate,
)
from .helpers import build_list_response


# ---- Category ----
category_router = APIRouter(prefix="/categories", tags=["categories"])
category_sort = make_sort_params(*CATEGORY_SORTABLE)


@category_router.get("", response_model=Page[CategoryOut])
async def list_categories(
    db: AsyncSession = Depends(get_db),
    page=Depends(pagination_params),
    sort=Depends(category_sort),
):
    total, items = await category_crud.list(
        db, page.skip, page.limit, sort.sort_by, sort.order
    )
    return build_list_response(items, total, page)


@category_router.get("/{category_id}", response_model=CategoryOut)
async def get_category(category_id: int, db: AsyncSession = Depends(get_db)):
    return await category_crud.get(db, category_id)


@category_router.post("", response_model=CategoryOut, status_code=201)
async def create_category(payload: CategoryCreate, db: AsyncSession = Depends(get_db)):
    return await category_crud.create(db, payload.model_dump())


@category_router.put("/{category_id}", response_model=CategoryOut)
async def update_category(
    category_id: int, payload: CategoryUpdate, db: AsyncSession = Depends(get_db)
):
    return await category_crud.update(
        db, category_id, payload.model_dump(exclude_unset=True)
    )


@category_router.delete("/{category_id}", status_code=204)
async def delete_category(
    category_id: int, delete_reason: str = "", db: AsyncSession = Depends(get_db)
):
    await category_crud.delete(db, category_id, delete_reason)


# ---- Type ----
type_router = APIRouter(prefix="/types", tags=["types"])
type_sort = make_sort_params(*TYPE_SORTABLE)


@type_router.get("", response_model=Page[TypeOut])
async def list_types(
    db: AsyncSession = Depends(get_db),
    page=Depends(pagination_params),
    sort=Depends(type_sort),
):
    total, items = await type_crud.list(
        db, page.skip, page.limit, sort.sort_by, sort.order
    )
    return build_list_response(items, total, page)


@type_router.get("/{type_id}", response_model=TypeOut)
async def get_type(type_id: int, db: AsyncSession = Depends(get_db)):
    return await type_crud.get(db, type_id)


@type_router.post("", response_model=TypeOut, status_code=201)
async def create_type(payload: TypeCreate, db: AsyncSession = Depends(get_db)):
    return await type_crud.create(db, payload.model_dump())


@type_router.put("/{type_id}", response_model=TypeOut)
async def update_type(
    type_id: int, payload: TypeUpdate, db: AsyncSession = Depends(get_db)
):
    return await type_crud.update(db, type_id, payload.model_dump(exclude_unset=True))


@type_router.delete("/{type_id}", status_code=204)
async def delete_type(
    type_id: int, delete_reason: str = "", db: AsyncSession = Depends(get_db)
):
    await type_crud.delete(db, type_id, delete_reason)


# ---- Vendor ----
vendor_router = APIRouter(prefix="/vendors", tags=["vendors"])
vendor_sort = make_sort_params(*VENDOR_SORTABLE)


@vendor_router.get("", response_model=Page[VendorOut])
async def list_vendors(
    db: AsyncSession = Depends(get_db),
    page=Depends(pagination_params),
    sort=Depends(vendor_sort),
):
    total, items = await vendor_crud.list(
        db, page.skip, page.limit, sort.sort_by, sort.order
    )
    return build_list_response(items, total, page)


@vendor_router.get("/{vendor_id}", response_model=VendorOut)
async def get_vendor(vendor_id: int, db: AsyncSession = Depends(get_db)):
    return await vendor_crud.get(db, vendor_id)


@vendor_router.post("", response_model=VendorOut, status_code=201)
async def create_vendor(payload: VendorCreate, db: AsyncSession = Depends(get_db)):
    return await vendor_crud.create(db, payload.model_dump())


@vendor_router.put("/{vendor_id}", response_model=VendorOut)
async def update_vendor(
    vendor_id: int, payload: VendorUpdate, db: AsyncSession = Depends(get_db)
):
    return await vendor_crud.update(
        db, vendor_id, payload.model_dump(exclude_unset=True)
    )


@vendor_router.delete("/{vendor_id}", status_code=204)
async def delete_vendor(
    vendor_id: int, delete_reason: str = "", db: AsyncSession = Depends(get_db)
):
    await vendor_crud.delete(db, vendor_id, delete_reason)
