"""Followup resource router."""
from __future__ import annotations

from ..crud import followup_crud
from ..models import Followup
from ..routers.helpers import FilterSpec, make_router
from ..schemas.followups import (
    FOLLOWUP_SORTABLE,
    FollowupCreate,
    FollowupOut,
    FollowupUpdate,
)

router = make_router(
    "/followups",
    followup_crud,
    create_schema=FollowupCreate,
    update_schema=FollowupUpdate,
    out_schema=FollowupOut,
    sortable=FOLLOWUP_SORTABLE,
    pk_name="followup_id",
    filters=[
        FilterSpec(Followup.followup_client_id, "followup_client_id"),
        FilterSpec(Followup.followup_user_id, "followup_user_id"),
    ],
    protected=True,
    audit=True,
    permission_write=("followup", "write"),
)
