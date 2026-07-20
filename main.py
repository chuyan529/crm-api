"""Minimal FastAPI application entrypoint.

Run with::

    uvicorn main:app --reload
"""

from fastapi import FastAPI

app = FastAPI(title="CRM API", version="0.1.0")


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "CRM API is running"}
