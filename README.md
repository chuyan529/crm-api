# CRM API

A RESTful backend for the **CRM-API** system, built with FastAPI + SQLAlchemy (async)
for a MySQL 8 database (`chuyan_crm`). Designed as the data layer for an
Ant Design + React + TypeScript frontend.

## Features

- Async SQLAlchemy 2.0 ORM models mapping every `chuyan_crm` table.
- Pydantic v2 schemas (Create / Update / Response) per resource.
- Standard CRUD for all core resources with **soft delete** (`*_deleted = 'Y'`).
- Pagination (`skip` / `limit`) and sorting (`sort_by` / `order`) on list endpoints.
- Many-to-many relations via `z_permission_role` and `z_role_user` junction tables.
- Nested item endpoints for `quotation` / `invoice`.
- Read-only `log` resource.
- Unified error envelope: `{"error": {"code": "...", "message": ...}}`.

## Project layout

```
app/
├── main.py            # application entry (wires routers + handlers)
├── config.py          # env vars / DB DSN
├── models/            # SQLAlchemy ORM models (+ junction tables)
├── schemas/           # Pydantic request/response models
├── crud/              # DB operations (generic base + documents)
├── routers/           # per-resource API routers
├── dependencies/      # get_db session + pagination/sort deps
└── utils/             # soft-delete, error handling
main.py                # root entry: `uvicorn main:app --reload`
```

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then edit DB credentials
```

## Run

```bash
uvicorn main:app --reload
```

- API base path: `http://127.0.0.1:8000/api/v1`
- Interactive docs: `http://127.0.0.1:8000/api/v1/docs`
- Root info: `http://127.0.0.1:8000/`

## Conventions

- All DELETE operations are **soft deletes** (set `*_deleted = 'Y'`).
- `*_create` / `*_modify` timestamps are managed automatically.
- Only `log` is read-only; `setting` deletion is intentionally disabled.
