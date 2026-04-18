"""Consistent JSON error bodies for HTTP and validation failures."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def _status_code_to_error_code(status_code: int) -> str:
    # Use numeric codes for 422 — Starlette deprecates HTTP_422_UNPROCESSABLE_ENTITY name.
    return {
        status.HTTP_400_BAD_REQUEST: "bad_request",
        status.HTTP_401_UNAUTHORIZED: "unauthorized",
        status.HTTP_403_FORBIDDEN: "forbidden",
        status.HTTP_404_NOT_FOUND: "not_found",
        status.HTTP_409_CONFLICT: "conflict",
        422: "validation_error",
    }.get(status_code, "http_error")


def _normalize_http_detail(detail: Any) -> str:
    if isinstance(detail, str):
        return detail
    if isinstance(detail, list) and detail:
        first = detail[0]
        if isinstance(first, dict) and "msg" in first:
            return str(first["msg"])
        return str(first)
    return str(detail)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def validation_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "validation_error",
                    "message": "Invalid request",
                    "details": exc.errors(),
                }
            },
        )

    @app.exception_handler(HTTPException)
    async def http_handler(_request: Request, exc: HTTPException) -> JSONResponse:
        body: dict[str, Any] = {
            "error": {
                "code": _status_code_to_error_code(exc.status_code),
                "message": _normalize_http_detail(exc.detail),
            }
        }
        return JSONResponse(
            status_code=exc.status_code,
            content=body,
            headers=exc.headers,
        )
