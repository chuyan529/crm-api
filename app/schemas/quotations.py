"""Pydantic schemas for Quotation and QuotationItem resources."""
from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class QuotationItemBase(BaseModel):
    quotationitem_product_id: int
    quotationitem_producttypename: str = Field(..., max_length=30)
    quotationitem_productcode: str = Field(..., max_length=30)
    quotationitem_productname: str = Field(..., max_length=80)
    quotationitem_productdetail: str
    quotationitem_productprice: int
    quotationitem_producthour: int
    quotationitem_quantity: int
    quotationitem_subtotal: int


class QuotationItemCreate(QuotationItemBase):
    pass


class QuotationItemUpdate(BaseModel):
    quotationitem_product_id: Optional[int] = None
    quotationitem_producttypename: Optional[str] = Field(None, max_length=30)
    quotationitem_productcode: Optional[str] = Field(None, max_length=30)
    quotationitem_productname: Optional[str] = Field(None, max_length=80)
    quotationitem_productdetail: Optional[str] = None
    quotationitem_productprice: Optional[int] = None
    quotationitem_producthour: Optional[int] = None
    quotationitem_quantity: Optional[int] = None
    quotationitem_subtotal: Optional[int] = None


class QuotationItemOut(QuotationItemBase):
    model_config = ConfigDict(from_attributes=True)

    quotationitem_id: int
    quotationitem_quotation_id: int


class QuotationBase(BaseModel):
    quotation_user_id: int
    quotation_client_id: int
    quotation_language: str = Field("en", pattern="^(tc|sc|en)$")
    quotation_currency: str = Field(..., pattern="^(hkd|rmb|usd)$")
    quotation_hourlyrate: int
    quotation_number: str = Field(..., max_length=30)
    quotation_serial: int
    quotation_version: int
    quotation_usercompanyname: str = Field(..., max_length=80)
    quotation_usercompanyaddress: str = Field(..., max_length=300)
    quotation_usercompanyphone: str = Field(..., max_length=30)
    quotation_username: str = Field(..., max_length=80)
    quotation_userphone: str = Field(..., max_length=30)
    quotation_userfax: str = Field(..., max_length=30)
    quotation_useremail: str = Field(..., max_length=80)
    quotation_clientcompanyname: str = Field(..., max_length=80)
    quotation_clientcompanyaddress: str = Field(..., max_length=300)
    quotation_clientname: str = Field(..., max_length=80)
    quotation_clientphone: str = Field(..., max_length=30)
    quotation_clientfax: str = Field(..., max_length=30)
    quotation_clientemail: str = Field(..., max_length=80)
    quotation_total: int
    quotation_remark: str
    quotation_warranty: str
    quotation_delivery: str
    quotation_payment: str
    quotation_confirmed: str = Field("N", pattern="^(Y|N)$")
    quotation_issue: date


class QuotationCreate(QuotationBase):
    items: Optional[list[QuotationItemCreate]] = None


class QuotationUpdate(BaseModel):
    quotation_user_id: Optional[int] = None
    quotation_client_id: Optional[int] = None
    quotation_language: Optional[str] = Field(None, pattern="^(tc|sc|en)$")
    quotation_currency: Optional[str] = Field(None, pattern="^(hkd|rmb|usd)$")
    quotation_hourlyrate: Optional[int] = None
    quotation_number: Optional[str] = Field(None, max_length=30)
    quotation_serial: Optional[int] = None
    quotation_version: Optional[int] = None
    quotation_usercompanyname: Optional[str] = Field(None, max_length=80)
    quotation_usercompanyaddress: Optional[str] = Field(None, max_length=300)
    quotation_usercompanyphone: Optional[str] = Field(None, max_length=30)
    quotation_username: Optional[str] = Field(None, max_length=80)
    quotation_userphone: Optional[str] = Field(None, max_length=30)
    quotation_userfax: Optional[str] = Field(None, max_length=30)
    quotation_useremail: Optional[str] = Field(None, max_length=80)
    quotation_clientcompanyname: Optional[str] = Field(None, max_length=80)
    quotation_clientcompanyaddress: Optional[str] = Field(None, max_length=300)
    quotation_clientname: Optional[str] = Field(None, max_length=80)
    quotation_clientphone: Optional[str] = Field(None, max_length=30)
    quotation_clientfax: Optional[str] = Field(None, max_length=30)
    quotation_clientemail: Optional[str] = Field(None, max_length=80)
    quotation_total: Optional[int] = None
    quotation_remark: Optional[str] = None
    quotation_warranty: Optional[str] = None
    quotation_delivery: Optional[str] = None
    quotation_payment: Optional[str] = None
    quotation_confirmed: Optional[str] = Field(None, pattern="^(Y|N)$")
    quotation_issue: Optional[date] = None
    quotation_deletereason: Optional[str] = Field(None, max_length=80)


class QuotationOut(QuotationBase):
    model_config = ConfigDict(from_attributes=True)

    quotation_id: int
    quotation_deletereason: str
    quotation_create: datetime
    quotation_modify: datetime
    quotation_deleted: str
    items: list[QuotationItemOut] = []


QUOTATION_SORTABLE = {
    "quotation_id",
    "quotation_client_id",
    "quotation_number",
    "quotation_issue",
    "quotation_confirmed",
    "quotation_create",
    "quotation_modify",
}
