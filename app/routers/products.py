"""Product resource router."""
from __future__ import annotations

from ..crud import product_crud
from ..models import Product
from ..routers.helpers import FilterSpec, make_router
from ..schemas.products import (
    PRODUCT_SORTABLE,
    ProductCreate,
    ProductOut,
    ProductUpdate,
)

router = make_router(
    "/products",
    product_crud,
    create_schema=ProductCreate,
    update_schema=ProductUpdate,
    out_schema=ProductOut,
    sortable=PRODUCT_SORTABLE,
    pk_name="product_id",
    filters=[
        FilterSpec(Product.product_category_id, "product_category_id"),
        FilterSpec(Product.product_vendor_id, "product_vendor_id"),
        FilterSpec(Product.product_type_id, "product_type_id"),
    ],
    protected=True,
    audit=True,
    permission_write=("product", "write"),
)
