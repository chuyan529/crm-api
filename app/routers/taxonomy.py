"""Category, Type and Vendor resource routers (product taxonomy)."""
from __future__ import annotations

from ..crud import category_crud, type_crud, vendor_crud
from ..routers.helpers import make_router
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

category_router = make_router(
    "/categories",
    category_crud,
    create_schema=CategoryCreate,
    update_schema=CategoryUpdate,
    out_schema=CategoryOut,
    sortable=CATEGORY_SORTABLE,
    pk_name="category_id",
    protected=True,
    audit=True,
    permission_write=("category", "write"),
)

type_router = make_router(
    "/types",
    type_crud,
    create_schema=TypeCreate,
    update_schema=TypeUpdate,
    out_schema=TypeOut,
    sortable=TYPE_SORTABLE,
    pk_name="type_id",
    protected=True,
    audit=True,
    permission_write=("type", "write"),
)

vendor_router = make_router(
    "/vendors",
    vendor_crud,
    create_schema=VendorCreate,
    update_schema=VendorUpdate,
    out_schema=VendorOut,
    sortable=VENDOR_SORTABLE,
    pk_name="vendor_id",
    protected=True,
    audit=True,
    permission_write=("vendor", "write"),
)
