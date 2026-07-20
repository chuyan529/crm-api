"""Pydantic schemas for permission, role, setting and log resources."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# ---- Permission ----


class PermissionBase(BaseModel):
    permission_class: str = Field(..., max_length=80)
    permission_action: str = Field(..., max_length=80)


class PermissionCreate(PermissionBase):
    pass


class PermissionUpdate(BaseModel):
    permission_class: Optional[str] = Field(None, max_length=80)
    permission_action: Optional[str] = Field(None, max_length=80)


class PermissionOut(PermissionBase):
    model_config = ConfigDict(from_attributes=True)

    permission_id: int
    permission_create: datetime
    permission_modify: datetime
    permission_deleted: str


PERMISSION_SORTABLE = {
    "permission_id",
    "permission_class",
    "permission_action",
    "permission_create",
}


# ---- Role ----


class RoleBase(BaseModel):
    role_name: str = Field(..., max_length=80)


class RoleCreate(RoleBase):
    pass


class RoleUpdate(BaseModel):
    role_name: Optional[str] = Field(None, max_length=80)


class RoleOut(RoleBase):
    model_config = ConfigDict(from_attributes=True)

    role_id: int
    role_create: datetime
    role_modify: datetime
    role_deleted: str


ROLE_SORTABLE = {"role_id", "role_name", "role_create"}


# ---- Setting ----


class SettingBase(BaseModel):
    setting_name: str = Field(..., max_length=80)
    setting_value: str = Field(..., max_length=80)


class SettingCreate(SettingBase):
    pass


class SettingUpdate(BaseModel):
    setting_name: Optional[str] = Field(None, max_length=80)
    setting_value: Optional[str] = Field(None, max_length=80)


class SettingOut(SettingBase):
    model_config = ConfigDict(from_attributes=True)

    setting_id: int
    setting_modify: datetime


SETTING_SORTABLE = {"setting_id", "setting_name", "setting_modify"}


# ---- Log (read-only) ----


class LogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    log_id: int
    log_user_id: int
    log_ip: str
    log_path: str
    log_permissionclass: str
    log_permissionaction: str
    log_recordid: int
    log_sql: str
    log_create: datetime


LOG_SORTABLE = {"log_id", "log_user_id", "log_create"}
