"""Refresh-token storage model (supports JWT refresh + revocation)."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from ..dependencies.database import Base


class RefreshToken(Base):
    __tablename__ = "refresh_token"

    refresh_token_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    refresh_token_user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("user.user_id"), nullable=False, index=True
    )
    refresh_token_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    refresh_token_expires: Mapped[datetime] = mapped_column(
        DateTime, nullable=False
    )
    refresh_token_revoked: Mapped[str] = mapped_column(
        String(1), nullable=False, server_default="N"
    )
    refresh_token_create: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
