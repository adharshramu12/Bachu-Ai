"""Application errors and the handlers that render them as the shared
``ApiError`` envelope (see packages/types/src/api.ts).

Every error response has the shape::

    {"ok": false, "error": {"type", "title", "status", "detail", "issues"?}}
"""

from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import get_logger

logger = get_logger("errors")

_ERROR_BASE = "https://bachu.app/errors"


class AppError(Exception):
    """Base class for expected, typed application errors."""

    status_code: int = status.HTTP_400_BAD_REQUEST
    error_type: str = "about:blank"
    title: str = "Bad Request"

    def __init__(self, detail: str | None = None) -> None:
        self.detail = detail
        super().__init__(detail or self.title)


class NotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    error_type = f"{_ERROR_BASE}/not-found"
    title = "Not Found"


class ConflictError(AppError):
    status_code = status.HTTP_409_CONFLICT
    error_type = f"{_ERROR_BASE}/conflict"
    title = "Conflict"


class ValidationAppError(AppError):
    status_code = 422  # Unprocessable Content
    error_type = f"{_ERROR_BASE}/validation"
    title = "Validation Error"


def _envelope(
    *,
    type_: str,
    title: str,
    status_code: int,
    detail: str | None = None,
    issues: list[dict[str, str]] | None = None,
) -> JSONResponse:
    error: dict[str, object] = {"type": type_, "title": title, "status": status_code}
    if detail:
        error["detail"] = detail
    if issues:
        error["issues"] = issues
    return JSONResponse(status_code=status_code, content={"ok": False, "error": error})


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        return _envelope(
            type_=exc.error_type,
            title=exc.title,
            status_code=exc.status_code,
            detail=exc.detail,
        )

    @app.exception_handler(RequestValidationError)
    async def _handle_validation(_: Request, exc: RequestValidationError) -> JSONResponse:
        issues = [
            {"field": ".".join(str(p) for p in err["loc"] if p != "body"), "message": err["msg"]}
            for err in exc.errors()
        ]
        return _envelope(
            type_=f"{_ERROR_BASE}/validation",
            title="Validation Error",
            status_code=422,
            detail="Request payload failed validation.",
            issues=issues,
        )

    @app.exception_handler(StarletteHTTPException)
    async def _handle_http(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        return _envelope(
            type_="about:blank",
            title=str(exc.detail) if exc.detail else "HTTP Error",
            status_code=exc.status_code,
        )

    @app.exception_handler(Exception)
    async def _handle_unexpected(_: Request, exc: Exception) -> JSONResponse:
        logger.error("unhandled_exception", error=str(exc), exc_info=True)
        return _envelope(
            type_=f"{_ERROR_BASE}/internal",
            title="Internal Server Error",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred.",
        )
