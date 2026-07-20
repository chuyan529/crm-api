"""Unified API error handling and response utilities."""
from __future__ import annotations

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.status import (
    HTTP_400_BAD_REQUEST,
    HTTP_404_NOT_FOUND,
    HTTP_409_CONFLICT,
    HTTP_500_INTERNAL_SERVER_ERROR,
)

HTTP_422_UNPROCESSABLE_ENTITY = 422


class APIError(HTTPException):
    """Base application error carrying a stable machine-readable ``code``."""

    def __init__(self, status_code: int, code: str, detail: str) -> None:
        super().__init__(status_code=status_code, detail=detail)
        self.code = code


class NotFoundError(APIError):
    def __init__(self, resource: str = "Resource") -> None:
        super().__init__(
            status_code=HTTP_404_NOT_FOUND,
            code="NOT_FOUND",
            detail=f"{resource} not found",
        )


class ConflictError(APIError):
    def __init__(self, detail: str = "Resource conflict") -> None:
        super().__init__(
            status_code=HTTP_409_CONFLICT, code="CONFLICT", detail=detail
        )


class BadRequestError(APIError):
    def __init__(self, detail: str = "Bad request") -> None:
        super().__init__(
            status_code=HTTP_400_BAD_REQUEST, code="BAD_REQUEST", detail=detail
        )


def format_error(status_code: int, code: str, detail: object) -> dict:
    return {"error": {"code": code, "message": detail}}


async def api_error_handler(request: Request, exc: APIError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=format_error(exc.status_code, exc.code, exc.detail),
    )


async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=HTTP_422_UNPROCESSABLE_ENTITY,
        content=format_error(
            HTTP_422_UNPROCESSABLE_ENTITY,
            "VALIDATION_ERROR",
            exc.errors(),
        ),
    )


async def unhandled_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    return JSONResponse(
        status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        content=format_error(
            HTTP_500_INTERNAL_SERVER_ERROR,
            "INTERNAL_ERROR",
            "An unexpected error occurred.",
        ),
    )
