"""
core/exceptions.py
Domain exception hierarchy and FastAPI exception handlers.
All handlers return a consistent JSON envelope:
  { "error": "<type>", "detail": "<message>", "status": <code> }
"""

from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError


# ── Domain exceptions ──────────────────────────────────────────────────────────

class CareerVerseError(Exception):
    """Base exception for all application-level errors."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_type: str = "internal_error"

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


class NotFoundError(CareerVerseError):
    """Raised when a requested resource does not exist."""

    status_code = status.HTTP_404_NOT_FOUND
    error_type = "not_found"


class ConflictError(CareerVerseError):
    """Raised on duplicate / conflicting resource creation."""

    status_code = status.HTTP_409_CONFLICT
    error_type = "conflict"


class AuthenticationError(CareerVerseError):
    """Raised when credentials are invalid."""

    status_code = status.HTTP_401_UNAUTHORIZED
    error_type = "authentication_error"


class LLMError(CareerVerseError):
    """Raised when all LLM providers fail."""

    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    error_type = "llm_unavailable"


class ProviderError(CareerVerseError):
    """Raised when all external job API providers fail."""

    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    error_type = "provider_error"


# ── Response helper ────────────────────────────────────────────────────────────

def _error_response(error_type: str, detail: str, status_code: int) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": error_type, "detail": detail, "status": status_code},
    )


# ── Handler registration ───────────────────────────────────────────────────────

def register_exception_handlers(app: FastAPI) -> None:
    """Attach all exception handlers to *app*.

    Args:
        app: The FastAPI application instance.
    """

    @app.exception_handler(CareerVerseError)
    async def _domain_error(request: Request, exc: CareerVerseError) -> JSONResponse:
        return _error_response(exc.error_type, exc.detail, exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def _validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        # Flatten Pydantic v2 error list into a readable string
        messages = "; ".join(
            f"{' → '.join(str(l) for l in e['loc'])}: {e['msg']}"
            for e in exc.errors()
        )
        return _error_response("validation_error", messages, status.HTTP_422_UNPROCESSABLE_ENTITY)

    @app.exception_handler(IntegrityError)
    async def _integrity_error(request: Request, exc: IntegrityError) -> JSONResponse:
        return _error_response("conflict", "Duplicate or constraint violation", status.HTTP_409_CONFLICT)

    @app.exception_handler(Exception)
    async def _unhandled(request: Request, exc: Exception) -> JSONResponse:
        return _error_response("internal_error", "An unexpected error occurred", status.HTTP_500_INTERNAL_SERVER_ERROR)
