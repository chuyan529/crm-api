"""Client resource router."""
from __future__ import annotations

from ..crud import client_crud
from ..models import Client
from ..routers.helpers import FilterSpec, make_router
from ..schemas.clients import CLIENT_SORTABLE, ClientCreate, ClientOut, ClientUpdate

router = make_router(
    "/clients",
    client_crud,
    create_schema=ClientCreate,
    update_schema=ClientUpdate,
    out_schema=ClientOut,
    sortable=CLIENT_SORTABLE,
    pk_name="client_id",
    filters=[FilterSpec(Client.client_user_id, "client_user_id")],
    protected=True,
    audit=True,
    permission_write=("client", "write"),
)
