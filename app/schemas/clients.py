"""Pydantic schemas for the Client resource."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ClientBase(BaseModel):
    client_user_id: int
    client_firstname: str = Field(..., max_length=80)
    client_lastname: str = Field(..., max_length=80)
    client_gender: str = Field(..., pattern="^(M|F)$")
    client_jobtitle: str = Field(..., max_length=30)
    client_phone: str = Field(..., max_length=30)
    client_fax: str = Field(..., max_length=30)
    client_email: str = Field(..., max_length=300)
    client_whatsapp: str = Field(..., max_length=30)
    client_wechat: str = Field(..., max_length=30)
    client_qq: str = Field(..., max_length=30)
    client_companyname: str = Field(..., max_length=80)
    client_companydescription: str
    client_companyaddress: str = Field(..., max_length=300)
    client_companyphone: str = Field(..., max_length=30)
    client_companyfax: str = Field(..., max_length=30)
    client_companyemail: str = Field(..., max_length=300)
    client_companywebsite: str = Field(..., max_length=300)
    client_companyremark: str
    client_from: str = Field(..., max_length=30)


class ClientCreate(ClientBase):
    pass


class ClientUpdate(BaseModel):
    client_user_id: Optional[int] = None
    client_firstname: Optional[str] = Field(None, max_length=80)
    client_lastname: Optional[str] = Field(None, max_length=80)
    client_gender: Optional[str] = Field(None, pattern="^(M|F)$")
    client_jobtitle: Optional[str] = Field(None, max_length=30)
    client_phone: Optional[str] = Field(None, max_length=30)
    client_fax: Optional[str] = Field(None, max_length=30)
    client_email: Optional[str] = Field(None, max_length=300)
    client_whatsapp: Optional[str] = Field(None, max_length=30)
    client_wechat: Optional[str] = Field(None, max_length=30)
    client_qq: Optional[str] = Field(None, max_length=30)
    client_companyname: Optional[str] = Field(None, max_length=80)
    client_companydescription: Optional[str] = None
    client_companyaddress: Optional[str] = Field(None, max_length=300)
    client_companyphone: Optional[str] = Field(None, max_length=30)
    client_companyfax: Optional[str] = Field(None, max_length=30)
    client_companyemail: Optional[str] = Field(None, max_length=300)
    client_companywebsite: Optional[str] = Field(None, max_length=300)
    client_companyremark: Optional[str] = None
    client_from: Optional[str] = Field(None, max_length=30)
    client_deletereason: Optional[str] = Field(None, max_length=300)


class ClientOut(ClientBase):
    model_config = ConfigDict(from_attributes=True)

    client_id: int
    client_deletereason: str
    client_create: datetime
    client_modify: datetime
    client_deleted: str


CLIENT_SORTABLE = {
    "client_id",
    "client_firstname",
    "client_lastname",
    "client_companyname",
    "client_email",
    "client_create",
    "client_modify",
}
