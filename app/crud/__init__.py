"""CRUD instances for every ORM model."""
from __future__ import annotations

from ..models import (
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
from .base import CRUD

user_crud = CRUD(User)
client_crud = CRUD(Client)
product_crud = CRUD(Product)
category_crud = CRUD(Category)
type_crud = CRUD(Type)
vendor_crud = CRUD(Vendor)
quotation_crud = CRUD(Quotation)
quotation_item_crud = CRUD(QuotationItem)
invoice_crud = CRUD(Invoice)
invoice_item_crud = CRUD(InvoiceItem)
followup_crud = CRUD(Followup)
permission_crud = CRUD(Permission)
role_crud = CRUD(Role)
setting_crud = CRUD(Setting)
log_crud = CRUD(Log)
