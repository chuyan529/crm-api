"""Pydantic schemas for the Followup resource."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class FollowupBase(BaseModel):
    followup_client_id: int
    followup_user_id: int
    followup_recall: datetime
    followup_remark: str


class FollowupCreate(FollowupBase):
    pass


class FollowupUpdate(BaseModel):
    followup_client_id: Optional[int] = None
    followup_user_id: Optional[int] = None
    followup_recall: Optional[datetime] = None
    followup_remark: Optional[str] = None


class FollowupOut(FollowupBase):
    model_config = ConfigDict(from_attributes=True)

    followup_id: int
    followup_create: datetime


FOLLOWUP_SORTABLE = {
    "followup_id",
    "followup_client_id",
    "followup_user_id",
    "followup_recall",
    "followup_create",
}
