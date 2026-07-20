"""Permission, Role and Setting resource routers + many-to-many bindings."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.deps import get_current_user, require_permission
from ..crud import permission_crud, role_crud, setting_crud, user_crud
from ..dependencies.database import get_db
from ..models import Role, User, z_permission_role, z_role_user
from ..routers.helpers import make_router
from ..schemas.rbac import (
    PERMISSION_SORTABLE,
    PermissionCreate,
    PermissionOut,
    PermissionUpdate,
    ROLE_SORTABLE,
    RoleCreate,
    RoleOut,
    RoleUpdate,
    SETTING_SORTABLE,
    SettingCreate,
    SettingOut,
    SettingUpdate,
)
from ..utils.errors import BadRequestError

permission_router = make_router(
    "/permissions",
    permission_crud,
    create_schema=PermissionCreate,
    update_schema=PermissionUpdate,
    out_schema=PermissionOut,
    sortable=PERMISSION_SORTABLE,
    pk_name="permission_id",
    protected=True,
    audit=True,
    permission_write=("permission", "write"),
)

role_router = make_router(
    "/roles",
    role_crud,
    create_schema=RoleCreate,
    update_schema=RoleUpdate,
    out_schema=RoleOut,
    sortable=ROLE_SORTABLE,
    pk_name="role_id",
    protected=True,
    audit=True,
    permission_write=("role", "write"),
)

setting_router = make_router(
    "/settings",
    setting_crud,
    create_schema=SettingCreate,
    update_schema=SettingUpdate,
    out_schema=SettingOut,
    sortable=SETTING_SORTABLE,
    pk_name="setting_id",
    can_delete=False,
    protected=True,
    audit=True,
    permission_write=("setting", "write"),
)


async def _bind(table, parent_col, child_col, parent_id: int, child_id: int, db):
    """Idempotently insert a row into a junction table."""
    exists = (
        await db.execute(
            select(table).where(
                table.c[parent_col] == parent_id, table.c[child_col] == child_id
            )
        )
    ).first()
    if not exists:
        await db.execute(
            table.insert().values({parent_col: parent_id, child_col: child_id})
        )
        await db.commit()


@role_router.post("/{role_id}/permissions/{permission_id}", status_code=204)
async def attach_permission(
    role_id: int,
    permission_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_permission("role", "write")),
):
    await role_crud.get(db, role_id)
    await permission_crud.get(db, permission_id)
    await _bind(
        z_permission_role,
        "z_permission_role_role_id",
        "z_permission_role_permission_id",
        role_id,
        permission_id,
        db,
    )


@role_router.delete("/{role_id}/permissions/{permission_id}", status_code=204)
async def detach_permission(
    role_id: int,
    permission_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_permission("role", "write")),
):
    await db.execute(
        z_permission_role.delete().where(
            z_permission_role.c.z_permission_role_role_id == role_id,
            z_permission_role.c.z_permission_role_permission_id == permission_id,
        )
    )
    await db.commit()


@role_router.post("/{role_id}/users/{user_id}", status_code=204)
async def attach_user(
    role_id: int,
    user_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_permission("role", "write")),
):
    await role_crud.get(db, role_id)
    await user_crud.get(db, user_id)
    await _bind(
        z_role_user,
        "z_role_user_role_id",
        "z_role_user_user_id",
        role_id,
        user_id,
        db,
    )


@role_router.delete("/{role_id}/users/{user_id}", status_code=204)
async def detach_user(
    role_id: int,
    user_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_permission("role", "write")),
):
    await db.execute(
        z_role_user.delete().where(
            z_role_user.c.z_role_user_role_id == role_id,
            z_role_user.c.z_role_user_user_id == user_id,
        )
    )
    await db.commit()


# Settings have no soft-delete column; deletion is intentionally unsupported.
# The endpoint is kept (and protected) purely to return a clear error.
@setting_router.delete("/{setting_id}", status_code=204)
async def delete_setting(
    setting_id: int,
    user: User = Depends(require_permission("setting", "write")),
):
    raise BadRequestError("Setting deletion is not supported")
