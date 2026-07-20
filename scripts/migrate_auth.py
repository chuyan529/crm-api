"""One-off DB migration for the auth layer.

Adds:
  * ``user.user_password_hash`` column (varchar(255), nullable)
  * ``refresh_token`` table

Uses the async engine from the app so it targets the live ``chuyan_crm`` DB.
Re-runnable: ALTER ignores "already exists", and ``create_all`` only adds the
missing ``refresh_token`` table.

Run with the activated venv:

    python scripts/migrate_auth.py
"""
from __future__ import annotations

import asyncio

from sqlalchemy import text

from app.dependencies.database import Base, engine
from app.models import RefreshToken, User


async def migrate() -> None:
    async with engine.begin() as conn:
        # 1. Add the password-hash column if it is missing.
        #    `SHOW COLUMNS` is MySQL-specific; guard against double-run.
        cols = await conn.execute(text("SHOW COLUMNS FROM `user`"))
        existing = {row[0] for row in cols}
        if "user_password_hash" not in existing:
            await conn.execute(
                text(
                    "ALTER TABLE `user` "
                    "ADD COLUMN `user_password_hash` VARCHAR(255) NULL"
                )
            )
            print("Added user.user_password_hash")
        else:
            print("user.user_password_hash already present; skipped.")

        # 2. Create the refresh_token table if it does not exist.
        #    create_all only creates missing tables, leaving others untouched.
        await conn.run_sync(
            Base.metadata.create_all, tables=[RefreshToken.__table__]
        )
        print("Ensured refresh_token table exists.")

        # 3. Ensure *_create/*_modify defaults to CURRENT_TIMESTAMP on legacy
        #    tables that are missing it, producing un-parseable '0000-00-00'
        #    values. We also backfill existing zero-date rows.
        for table, cols in [
            ("log", ["log_create"]),
            ("permission", ["permission_create", "permission_modify"]),
            ("role", ["role_create", "role_modify"]),
        ]:
            for col in cols:
                await conn.execute(
                    text(
                        f"ALTER TABLE `{table}` MODIFY `{col}` "
                        "DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP"
                    )
                )
                await conn.execute(
                    text(
                        f"UPDATE `{table}` SET `{col}` = CURRENT_TIMESTAMP "
                        f"WHERE `{col}` IS NULL OR `{col}` = '0000-00-00 00:00:00'"
                    )
                )
            print(f"Fixed {table} zero-date columns: {', '.join(cols)}")

    await engine.dispose()
    print("Migration complete.")


if __name__ == "__main__":
    asyncio.run(migrate())
