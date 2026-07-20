"""Seed RBAC data: permission rows + an ``admin`` role with all permissions.

Idempotent — existing permissions/roles are matched by unique key and reused,
so re-running never creates duplicates.

Usage:
    python scripts/seed_rbac.py            # create admin role + perms
    python scripts/seed_rbac.py --user-id 1  # also grant admin to user 1

The set of (class, action) pairs is derived from the permission classes wired
into the routers: read on logs and write on every resource.
"""
from __future__ import annotations

import argparse
import asyncio
from typing import Iterable

from sqlalchemy import select

from app.dependencies.database import AsyncSessionLocal, engine
from app.models import Permission, Role, User, z_permission_role, z_role_user


# Resource classes protected by require_permission(..., "write").
RESOURCE_CLASSES = (
    "user",
    "client",
    "product",
    "category",
    "type",
    "vendor",
    "quotation",
    "invoice",
    "followup",
    "permission",
    "role",
    "setting",
)

# Read-only permission classes.
READ_CLASSES = ("log",)


def _all_permissions() -> list[tuple[str, str]]:
    perms: list[tuple[str, str]] = []
    for cls in RESOURCE_CLASSES:
        perms.append((cls, "write"))
    for cls in READ_CLASSES:
        perms.append((cls, "read"))
    return perms


async def seed(target_user_id: int | None) -> None:
    async with AsyncSessionLocal() as session:
        # 1. Upsert permissions.
        created_perms: dict[tuple[str, str], int] = {}
        for perm_class, perm_action in _all_permissions():
            row = (
                await session.execute(
                    select(Permission).where(
                        Permission.permission_class == perm_class,
                        Permission.permission_action == perm_action,
                    )
                )
            ).scalar_one_or_none()
            if row is None:
                row = Permission(
                    permission_class=perm_class, permission_action=perm_action
                )
                session.add(row)
                await session.flush()
                print(f"Created permission {perm_class}.{perm_action} (id={row.permission_id})")
            created_perms[(perm_class, perm_action)] = row.permission_id

        # 2. Upsert admin role.
        admin = (
            await session.execute(select(Role).where(Role.role_name == "admin"))
        ).scalar_one_or_none()
        if admin is None:
            admin = Role(role_name="admin")
            session.add(admin)
            await session.flush()
            print(f"Created role 'admin' (id={admin.role_id})")
        else:
            print(f"Reusing role 'admin' (id={admin.role_id})")

        # 3. Link every permission to the admin role (idempotent).
        for perm_id in created_perms.values():
            exists = await session.execute(
                select(z_permission_role).where(
                    z_permission_role.c.z_permission_role_role_id == admin.role_id,
                    z_permission_role.c.z_permission_role_permission_id == perm_id,
                )
            )
            if exists.first() is None:
                await session.execute(
                    z_permission_role.insert().values(
                        z_permission_role_role_id=admin.role_id,
                        z_permission_role_permission_id=perm_id,
                    )
                )
        print(f"Linked {len(created_perms)} permissions to admin role.")

        # 4. Optionally grant the admin role to a user.
        if target_user_id is not None:
            user = (
                await session.execute(
                    select(User).where(User.user_id == target_user_id)
                )
            ).scalar_one_or_none()
            if user is None:
                print(f"User id={target_user_id} not found; skipping role grant.")
            else:
                exists = await session.execute(
                    select(z_role_user).where(
                        z_role_user.c.z_role_user_role_id == admin.role_id,
                        z_role_user.c.z_role_user_user_id == target_user_id,
                    )
                )
                if exists.first() is None:
                    await session.execute(
                        z_role_user.insert().values(
                            z_role_user_role_id=admin.role_id,
                            z_role_user_user_id=target_user_id,
                        )
                    )
                    print(f"Granted admin role to user id={target_user_id}.")
                else:
                    print(f"User id={target_user_id} already has admin role.")

        await session.commit()

    await engine.dispose()
    print("Seed complete.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--user-id",
        type=int,
        default=None,
        help="Grant the admin role to this user id after seeding.",
    )
    args = parser.parse_args()
    asyncio.run(seed(args.user_id))


if __name__ == "__main__":
    main()
