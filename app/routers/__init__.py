"""Router package exports."""
from __future__ import annotations

from .clients import router as clients_router
from .followups import router as followups_router
from .invoices import router as invoices_router
from .logs import router as logs_router
from .products import router as products_router
from .quotations import router as quotations_router
from .rbac import (
    permission_router,
    role_router,
    setting_router,
)
from .taxonomy import category_router, type_router, vendor_router
from .users import router as users_router

__all__ = [
    "users_router",
    "clients_router",
    "products_router",
    "category_router",
    "type_router",
    "vendor_router",
    "quotations_router",
    "invoices_router",
    "followups_router",
    "permission_router",
    "role_router",
    "setting_router",
    "logs_router",
]
