"""Permission, Role and Setting resource routers."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..dependencies.database import get_db
from ..dependencies.pagination import pagination_params, make_sort_params
from ..crud import permission_crud, role_crud, setting_crud, user_crud
from ..models import Permission, Role, Setting, z_permission_role, z_role_user
from ..schemas.common import Page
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
from ..utils.errors import NotFoundError
from .helpers import build_list_response


# ---- Permission ----
permission_router = APIRouter(prefix="/permissions", tags=["permissions"])
permission_sort = make_sort_params(*PERMISSION_SORTABLE)


@permission_router.get("", response_model=Page[PermissionOut])
async def list_permissions(
    db: AsyncSession = Depends(get_db),
    page=Depends(pagination_params),
    sort=Depends(permission_sort),
):
    total, items = await permission_crud.list(
        db, page.skip, page.limit, sort.sort_by, sort.order
    )
    return build_list_response(items, total, page)


@permission_router.get("/{permission_id}", response_model=PermissionOut)
async def get_permission(permission_id: int, db: AsyncSession = Depends(get_db)):
    return await permission_crud.get(db, permission_id)


@permission_router.post("", response_model=PermissionOut, status_code=201)
async def create_permission(
    payload: PermissionCreate, db: AsyncSession = Depends(get_db)
):
    return await permission_crud.create(db, payload.model_dump())


@permission_router.put("/{permission_id}", response_model=PermissionOut)
async def update_permission(
    permission_id: int, payload: PermissionUpdate, db: AsyncSession = Depends(get_db)
):
    return await permission_crud.update(
        db, permission_id, payload.model_dump(exclude_unset=True)
    )


@permission_router.delete("/{permission_id}", status_code=204)
async def delete_permission(
    permission_id: int, delete_reason: str = "", db: AsyncSession = Depends(get_db)
):
    await permission_crud.delete(db, permission_id, delete_reason)


# ---- Role ----
role_router = APIRouter(prefix="/roles", tags=["roles"])
role_sort = make_sort_params(*ROLE_SORTABLE)


@role_router.get("", response_model=Page[RoleOut])
async def list_roles(
    db: AsyncSession = Depends(get_db),
    page=Depends(pagination_params),
    sort=Depends(role_sort),
):
    total, items = await role_crud.list(
        db, page.skip, page.limit, sort.sort_by, sort.order
    )
    return build_list_response(items, total, page)


@role_router.get("/{role_id}", response_model=RoleOut)
async def get_role(role_id: int, db: AsyncSession = Depends(get_db)):
    return await role_crud.get(db, role_id)


@role_router.post("", response_model=RoleOut, status_code=201)
async def create_role(payload: RoleCreate, db: AsyncSession = Depends(get_db)):
    return await role_crud.create(db, payload.model_dump())


@role_router.put("/{role_id}", response_model=RoleOut)
async def update_role(
    role_id: int, payload: RoleUpdate, db: AsyncSession = Depends(get_db)
):
    return await role_crud.update(db, role_id, payload.model_dump(exclude_unset=True))


@role_router.delete("/{role_id}", status_code=204)
async def delete_role(
    role_id: int, delete_reason: str = "", db: AsyncSession = Depends(get_db)
):
    await role_crud.delete(db, role_id, delete_reason)


@role_router.post("/{role_id}/permissions/{permission_id}", status_code=204)
async def attach_permission(
    role_id: int, permission_id: int, db: AsyncSession = Depends(get_db)
):
    await role_crud.get(db, role_id)
    await permission_crud.get(db, permission_id)
    exists = (
        await db.execute(
            select(z_permission_role).where(
                z_permission_role.c.z_permission_role_role_id == role_id,
                z_permission_role.c.z_permission_role_permission_id == permission_id,
            )
        )
    ).first()
    if not exists:
        await db.execute(
            z_permission_role.insert().values(
                z_permission_role_role_id=role_id,
                z_permission_role_permission_id=permission_id,
            )
        )
        await db.commit()


@role_router.delete("/{role_id}/permissions/{permission_id}", status_code=204)
async def detach_permission(
    role_id: int, permission_id: int, db: AsyncSession = Depends(get_db)
):
    await db.execute(
        z_permission_role.delete().where(
            z_permission_role.c.z_permission_role_role_id == role_id,
            z_permission_role.c.z_permission_role_permission_id == permission_id,
        )
    )
    await db.commit()


@role_router.post("/{role_id}/users/{user_id}", status_code=204)
async def attach_user(role_id: int, user_id: int, db: AsyncSession = Depends(get_db)):
    await role_crud.get(db, role_id)
    await user_crud.get(db, user_id)
    exists = (
        await db.execute(
            select(z_role_user).where(
                z_role_user.c.z_role_user_role_id == role_id,
                z_role_user.c.z_role_user_user_id == user_id,
            )
        )
    ).first()
    if not exists:
        await db.execute(
            z_role_user.insert().values(
                z_role_user_role_id=role_id,
                z_role_user_user_id=user_id,
            )
        )
        await db.commit()


@role_router.delete("/{role_id}/users/{user_id}", status_code=204)
async def detach_user(role_id: int, user_id: int, db: AsyncSession = Depends(get_db)):
    await db.execute(
        z_role_user.delete().where(
            z_role_user.c.z_role_user_role_id == role_id,
            z_role_user.c.z_role_user_user_id == user_id,
        )
    )
    await db.commit()


# ---- Setting ----
setting_router = APIRouter(prefix="/settings", tags=["settings"])
setting_sort = make_sort_params(*SETTING_SORTABLE, default="setting_modify")


@setting_router.get("", response_model=Page[SettingOut])
async def list_settings(
    db: AsyncSession = Depends(get_db),
    page=Depends(pagination_params),
    sort=Depends(setting_sort),
):
    total, items = await setting_crud.list(
        db, page.skip, page.limit, sort.sort_by, sort.order
    )
    return build_list_response(items, total, page)


@setting_router.get("/{setting_id}", response_model=SettingOut)
async def get_setting(setting_id: int, db: AsyncSession = Depends(get_db)):
    return await setting_crud.get(db, setting_id)


@setting_router.post("", response_model=SettingOut, status_code=201)
async def create_setting(payload: SettingCreate, db: AsyncSession = Depends(get_db)):
    return await setting_crud.create(db, payload.model_dump())


@setting_router.put("/{setting_id}", response_model=SettingOut)
async def update_setting(
    setting_id: int, payload: SettingUpdate, db: AsyncSession = Depends(get_db)
):
    return await setting_crud.update(
        db, setting_id, payload.model_dump(exclude_unset=True)
    )


@setting_router.delete("/{setting_id}", status_code=204)
async def delete_setting(setting_id: int, db: AsyncSession = Depends(get_db)):
    # settings have no soft-delete column; forbid removal to stay safe.
    raise NotFoundError("Setting deletion is not supported")
