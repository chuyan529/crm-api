"""Pydantic schemas for Invoice and InvoiceItem resources."""
from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class InvoiceItemBase(BaseModel):
    invoiceitem_product_id: int
    invoiceitem_producttypename: str = Field(..., max_length=30)
    invoiceitem_productcode: str = Field(..., max_length=30)
    invoiceitem_productname: str = Field(..., max_length=80)
    invoiceitem_productdetail: str
    invoiceitem_productprice: int
    invoiceitem_producthour: int
    invoiceitem_quantity: int
    invoiceitem_subtotal: int


class InvoiceItemCreate(InvoiceItemBase):
    pass


class InvoiceItemUpdate(BaseModel):
    invoiceitem_product_id: Optional[int] = None
    invoiceitem_producttypename: Optional[str] = Field(None, max_length=30)
    invoiceitem_productcode: Optional[str] = Field(None, max_length=30)
    invoiceitem_productname: Optional[str] = Field(None, max_length=80)
    invoiceitem_productdetail: Optional[str] = None
    invoiceitem_productprice: Optional[int] = None
    invoiceitem_producthour: Optional[int] = None
    invoiceitem_quantity: Optional[int] = None
    invoiceitem_subtotal: Optional[int] = None


class InvoiceItemOut(InvoiceItemBase):
    model_config = ConfigDict(from_attributes=True)

    invoiceitem_id: int
    invoiceitem_invoice_id: int


class InvoiceBase(BaseModel):
    invoice_user_id: int
    invoice_client_id: int
    invoice_language: str = Field("en", pattern="^(en|tc|sc)$")
    invoice_currency: str = Field(..., pattern="^(rmb|hkd|aud|usd)$")
    invoice_chop: str = Field("china", pattern="^(china|hongkong)$")
    invoice_hourlyrate: int
    invoice_number: str = Field(..., max_length=30)
    invoice_quotationnumber: str = Field(..., max_length=30)
    invoice_serial: int
    invoice_usercompanyname: str = Field(..., max_length=80)
    invoice_usercompanyaddress: str = Field(..., max_length=300)
    invoice_usercompanyphone: str = Field(..., max_length=30)
    invoice_username: str = Field(..., max_length=80)
    invoice_userphone: str = Field(..., max_length=30)
    invoice_userfax: str = Field(..., max_length=30)
    invoice_useremail: str = Field(..., max_length=80)
    invoice_clientcompanyname: str = Field(..., max_length=80)
    invoice_clientcompanyaddress: str = Field(..., max_length=300)
    invoice_clientname: str = Field(..., max_length=80)
    invoice_clientphone: str = Field(..., max_length=30)
    invoice_clientfax: str = Field(..., max_length=30)
    invoice_clientemail: str = Field(..., max_length=80)
    invoice_total: int
    invoice_paid: int
    invoice_pay: int
    invoice_balance: int
    invoice_payment: str
    invoice_completed: str = Field("N", pattern="^(Y|N)$")
    invoice_accountremark: str = Field(..., max_length=80)
    invoice_issue: date


class InvoiceCreate(InvoiceBase):
    items: Optional[list[InvoiceItemCreate]] = None


class InvoiceUpdate(BaseModel):
    invoice_user_id: Optional[int] = None
    invoice_client_id: Optional[int] = None
    invoice_language: Optional[str] = Field(None, pattern="^(en|tc|sc)$")
    invoice_currency: Optional[str] = Field(None, pattern="^(rmb|hkd|aud|usd)$")
    invoice_chop: Optional[str] = Field(None, pattern="^(china|hongkong)$")
    invoice_hourlyrate: Optional[int] = None
    invoice_number: Optional[str] = Field(None, max_length=30)
    invoice_quotationnumber: Optional[str] = Field(None, max_length=30)
    invoice_serial: Optional[int] = None
    invoice_usercompanyname: Optional[str] = Field(None, max_length=80)
    invoice_usercompanyaddress: Optional[str] = Field(None, max_length=300)
    invoice_usercompanyphone: Optional[str] = Field(None, max_length=30)
    invoice_username: Optional[str] = Field(None, max_length=80)
    invoice_userphone: Optional[str] = Field(None, max_length=30)
    invoice_userfax: Optional[str] = Field(None, max_length=30)
    invoice_useremail: Optional[str] = Field(None, max_length=80)
    invoice_clientcompanyname: Optional[str] = Field(None, max_length=80)
    invoice_clientcompanyaddress: Optional[str] = Field(None, max_length=300)
    invoice_clientname: Optional[str] = Field(None, max_length=80)
    invoice_clientphone: Optional[str] = Field(None, max_length=30)
    invoice_clientfax: Optional[str] = Field(None, max_length=30)
    invoice_clientemail: Optional[str] = Field(None, max_length=80)
    invoice_total: Optional[int] = None
    invoice_paid: Optional[int] = None
    invoice_pay: Optional[int] = None
    invoice_balance: Optional[int] = None
    invoice_payment: Optional[str] = None
    invoice_completed: Optional[str] = Field(None, pattern="^(Y|N)$")
    invoice_accountremark: Optional[str] = Field(None, max_length=80)
    invoice_issue: Optional[date] = None
    invoice_deletereason: Optional[str] = Field(None, max_length=80)


class InvoiceOut(InvoiceBase):
    model_config = ConfigDict(from_attributes=True)

    invoice_id: int
    invoice_deletereason: str
    invoice_create: datetime
    invoice_modify: datetime
    invoice_deleted: str
    items: list[InvoiceItemOut] = []


INVOICE_SORTABLE = {
    "invoice_id",
    "invoice_client_id",
    "invoice_number",
    "invoice_quotationnumber",
    "invoice_issue",
    "invoice_completed",
    "invoice_create",
    "invoice_modify",
}
