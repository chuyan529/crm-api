"""Junction (many-to-many) tables: z_permission_role, z_role_user."""
from __future__ import annotations

from sqlalchemy import Column, ForeignKey, Integer, Table

from ..dependencies.database import Base

z_permission_role = Table(
    "z_permission_role",
    Base.metadata,
    Column(
        "z_permission_role_permission_id",
        Integer,
        ForeignKey("permission.permission_id"),
        primary_key=True,
        nullable=False,
    ),
    Column(
        "z_permission_role_role_id",
        Integer,
        ForeignKey("role.role_id"),
        primary_key=True,
        nullable=False,
    ),
)

z_role_user = Table(
    "z_role_user",
    Base.metadata,
    Column(
        "z_role_user_role_id",
        Integer,
        ForeignKey("role.role_id"),
        primary_key=True,
        nullable=False,
    ),
    Column(
        "z_role_user_user_id",
        Integer,
        ForeignKey("user.user_id"),
        primary_key=True,
        nullable=False,
    ),
)
