"""Pydantic schemas for the Product resource."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ProductBase(BaseModel):
    product_category_id: int
    product_vendor_id: int
    product_type_id: int
    product_code: str = Field(..., max_length=30)
    product_nameen: str = Field(..., max_length=80)
    product_nametc: str = Field(..., max_length=80)
    product_namesc: str = Field(..., max_length=80)
    product_detailen: str
    product_detailtc: str
    product_detailsc: str
    product_hour: int
    product_pricermb: int
    product_pricehkd: int
    product_priceusd: int


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    product_category_id: Optional[int] = None
    product_vendor_id: Optional[int] = None
    product_type_id: Optional[int] = None
    product_code: Optional[str] = Field(None, max_length=30)
    product_nameen: Optional[str] = Field(None, max_length=80)
    product_nametc: Optional[str] = Field(None, max_length=80)
    product_namesc: Optional[str] = Field(None, max_length=80)
    product_detailen: Optional[str] = None
    product_detailtc: Optional[str] = None
    product_detailsc: Optional[str] = None
    product_hour: Optional[int] = None
    product_pricermb: Optional[int] = None
    product_pricehkd: Optional[int] = None
    product_priceusd: Optional[int] = None


class ProductOut(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    product_create: datetime
    product_modify: datetime
    product_deleted: str


PRODUCT_SORTABLE = {
    "product_id",
    "product_category_id",
    "product_vendor_id",
    "product_type_id",
    "product_code",
    "product_nameen",
    "product_create",
    "product_modify",
}


class CategoryBase(BaseModel):
    category_name: str = Field(..., max_length=80)


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    category_name: Optional[str] = Field(None, max_length=80)


class CategoryOut(CategoryBase):
    model_config = ConfigDict(from_attributes=True)

    category_id: int
    category_create: datetime
    category_modify: datetime
    category_deleted: str


CATEGORY_SORTABLE = {"category_id", "category_name", "category_create"}


class TypeBase(BaseModel):
    type_name: str = Field(..., max_length=30)


class TypeCreate(TypeBase):
    pass


class TypeUpdate(BaseModel):
    type_name: Optional[str] = Field(None, max_length=30)
    type_deletereason: Optional[str] = Field(None, max_length=80)


class TypeOut(TypeBase):
    model_config = ConfigDict(from_attributes=True)

    type_id: int
    type_deletereason: str
    type_create: datetime
    type_modify: datetime
    type_deleted: str


TYPE_SORTABLE = {"type_id", "type_name", "type_create"}


class VendorBase(BaseModel):
    vendor_name: str = Field(..., max_length=30)


class VendorCreate(VendorBase):
    pass


class VendorUpdate(BaseModel):
    vendor_name: Optional[str] = Field(None, max_length=30)
    vendor_deletereason: Optional[str] = Field(None, max_length=80)


class VendorOut(VendorBase):
    model_config = ConfigDict(from_attributes=True)

    vendor_id: int
    vendor_deletereason: str
    vendor_create: datetime
    vendor_modify: datetime
    vendor_deleted: str


VENDOR_SORTABLE = {"vendor_id", "vendor_name", "vendor_create"}
