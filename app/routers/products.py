"""Product resource router (with category/type/vendor sub-resources)."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies.database import get_db
from ..dependencies.pagination import pagination_params, make_sort_params
from ..crud import product_crud
from ..models import Product
from ..schemas.common import Page
from ..schemas.products import (
    PRODUCT_SORTABLE,
    ProductCreate,
    ProductOut,
    ProductUpdate,
)
from .helpers import build_list_response

router = APIRouter(prefix="/products", tags=["products"])

sort_dep = make_sort_params(*PRODUCT_SORTABLE)


@router.get("", response_model=Page[ProductOut])
async def list_products(
    db: AsyncSession = Depends(get_db),
    page=Depends(pagination_params),
    sort=Depends(sort_dep),
    product_category_id: Optional[int] = Query(None),
    product_vendor_id: Optional[int] = Query(None),
    product_type_id: Optional[int] = Query(None),
):
    filters = [
        (Product.product_category_id, product_category_id),
        (Product.product_vendor_id, product_vendor_id),
        (Product.product_type_id, product_type_id),
    ]
    total, items = await product_crud.list(
        db, page.skip, page.limit, sort.sort_by, sort.order, filters
    )
    return build_list_response(items, total, page)


@router.get("/{product_id}", response_model=ProductOut)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    return await product_crud.get(db, product_id)


@router.post("", response_model=ProductOut, status_code=201)
async def create_product(payload: ProductCreate, db: AsyncSession = Depends(get_db)):
    return await product_crud.create(db, payload.model_dump())


@router.put("/{product_id}", response_model=ProductOut)
async def update_product(
    product_id: int, payload: ProductUpdate, db: AsyncSession = Depends(get_db)
):
    return await product_crud.update(
        db, product_id, payload.model_dump(exclude_unset=True)
    )


@router.delete("/{product_id}", status_code=204)
async def delete_product(
    product_id: int, delete_reason: str = "", db: AsyncSession = Depends(get_db)
):
    await product_crud.delete(db, product_id, delete_reason)
