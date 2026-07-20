"""Log resource router (read-only)."""
from __future__ import annotations

from ..crud import log_crud
from ..models import Log
from ..routers.helpers import FilterSpec, make_router
from ..schemas.rbac import LOG_SORTABLE, LogOut

router = make_router(
    "/logs",
    log_crud,
    create_schema=LogOut,  # unused (read-only)
    update_schema=LogOut,  # unused (read-only)
    out_schema=LogOut,
    sortable=LOG_SORTABLE,
    pk_name="log_id",
    can_delete=False,
    filters=[FilterSpec(Log.log_user_id, "log_user_id")],
)
