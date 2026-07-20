"""Pydantic schemas for the User resource."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class UserBase(BaseModel):
    user_name: str = Field(..., max_length=80)
    user_username: str = Field(..., max_length=80)
    user_password: str = Field(..., max_length=80)
    user_phone: str = Field(..., max_length=30)
    user_fax: str = Field(..., max_length=30)
    user_email: str = Field(..., max_length=300)
    user_login: str = Field("N", pattern="^(Y|N)$")


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    user_name: Optional[str] = Field(None, max_length=80)
    user_username: Optional[str] = Field(None, max_length=80)
    user_password: Optional[str] = Field(None, max_length=80)
    user_phone: Optional[str] = Field(None, max_length=30)
    user_fax: Optional[str] = Field(None, max_length=30)
    user_email: Optional[str] = Field(None, max_length=300)
    user_login: Optional[str] = Field(None, pattern="^(Y|N)$")
    user_deletereason: Optional[str] = Field(None, max_length=80)


class UserOut(UserBase):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    user_deletereason: str
    user_create: datetime
    user_modify: datetime
    user_deleted: str


# Columns allowed for sorting on the user list endpoint.
USER_SORTABLE = {
    "user_id",
    "user_name",
    "user_username",
    "user_email",
    "user_login",
    "user_create",
    "user_modify",
}
