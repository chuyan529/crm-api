"""Pydantic schemas for the User resource."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ..core.security import hash_password


class UserBase(BaseModel):
    user_name: str = Field(..., max_length=80)
    user_username: str = Field(..., max_length=80)
    user_phone: str = Field(..., max_length=30)
    user_fax: str = Field(..., max_length=30)
    user_email: str = Field(..., max_length=300)
    user_login: str = Field("N", pattern="^(Y|N)$")


class UserCreate(UserBase):
    # Plaintext password is accepted on input only; it is hashed before persist.
    user_password: str = Field(..., max_length=80)
    # Computed from ``user_password``; never supplied by the client.
    user_password_hash: Optional[str] = Field(None, max_length=255)

    @model_validator(mode="after")
    def _hash_password(self) -> "UserCreate":
        if self.user_password:
            self.user_password_hash = hash_password(self.user_password)
            self.user_password = ""
        return self


class UserUpdate(BaseModel):
    user_name: Optional[str] = Field(None, max_length=80)
    user_username: Optional[str] = Field(None, max_length=80)
    user_password: Optional[str] = Field(None, max_length=80)
    user_phone: Optional[str] = Field(None, max_length=30)
    user_fax: Optional[str] = Field(None, max_length=30)
    user_email: Optional[str] = Field(None, max_length=300)
    user_login: Optional[str] = Field(None, pattern="^(Y|N)$")
    user_deletereason: Optional[str] = Field(None, max_length=80)
    # Computed from ``user_password`` when supplied; never client-supplied.
    user_password_hash: Optional[str] = Field(None, max_length=255)

    @model_validator(mode="after")
    def _hash_password(self) -> "UserUpdate":
        if self.user_password:
            self.user_password_hash = hash_password(self.user_password)
            self.user_password = ""
        return self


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
