"""Application entry point.

Run with::

    uvicorn main:app --reload

or, from the project root, ``uvicorn app.main:app --reload`` works too.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import API_V1_PREFIX, CORS_ORIGINS, PROJECT_NAME, VERSION
from app.dependencies.database import Base, engine
from app.models import (  # noqa: F401  (register all models)
    Category,
    Client,
    Followup,
    Invoice,
    InvoiceItem,
    Log,
    Permission,
    Product,
    Quotation,
    QuotationItem,
    Role,
    Setting,
    Type,
    User,
    Vendor,
)
from app.models.junction import z_permission_role, z_role_user  # noqa: F401
from app.routers import (
    auth_router,
    category_router,
    clients_router,
    followups_router,
    invoices_router,
    logs_router,
    permission_router,
    products_router,
    quotations_router,
    role_router,
    setting_router,
    type_router,
    users_router,
    vendor_router,
)
from app.utils.errors import (
    APIError,
    api_error_handler,
    unhandled_exception_handler,
    validation_error_handler,
)
from fastapi.exceptions import RequestValidationError

import logging

logger = logging.getLogger("crm")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Tables are expected to already exist in the MySQL database.
    # Call Base.metadata.create_all(engine) here only if you need auto-create.
    yield


app = FastAPI(title=PROJECT_NAME, version=VERSION, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(APIError, api_error_handler)
app.add_exception_handler(RequestValidationError, validation_error_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": f"{PROJECT_NAME} v{VERSION} is running", "docs": f"{API_V1_PREFIX}/docs"}

api_v1 = FastAPI(root_path=API_V1_PREFIX)

api_v1.add_exception_handler(APIError, api_error_handler)
api_v1.add_exception_handler(RequestValidationError, validation_error_handler)
api_v1.add_exception_handler(Exception, unhandled_exception_handler)

for r in (
    users_router,
    clients_router,
    products_router,
    category_router,
    type_router,
    vendor_router,
    quotations_router,
    invoices_router,
    followups_router,
    permission_router,
    role_router,
    setting_router,
    logs_router,
):
    api_v1.include_router(r)

api_v1.include_router(auth_router)

app.mount(API_V1_PREFIX, api_v1)


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": f"{PROJECT_NAME} v{VERSION} is running", "docs": f"{API_V1_PREFIX}/docs"}
