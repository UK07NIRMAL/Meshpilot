"""
Domain exception hierarchy + FastAPI exception handlers.

Services and repositories raise these domain exceptions rather than
HTTPException directly, so business logic stays framework-agnostic
(it could be reused by a CLI, a worker, or n8n callback handler
without importing FastAPI). Routers never need try/except — handlers
registered in `register_exception_handlers` translate every
MeshPilotError into the right HTTP response.
"""

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.logging import get_logger

logger = get_logger(__name__)


class MeshPilotError(Exception):
    """Base class for all domain-level errors."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "internal_error"

    def __init__(self, message: str, *, details: dict | None = None):
        self.message = message
        self.details = details or {}
        super().__init__(message)


class NotFoundError(MeshPilotError):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "not_found"


class ValidationError(MeshPilotError):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    error_code = "validation_error"


class AuthenticationError(MeshPilotError):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "authentication_error"


class AuthorizationError(MeshPilotError):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = "authorization_error"


class ConflictError(MeshPilotError):
    status_code = status.HTTP_409_CONFLICT
    error_code = "conflict"


class ToolAdapterError(MeshPilotError):
    """Raised when an external tool (Gmail, Slack, GitHub, ...) call fails."""

    status_code = status.HTTP_502_BAD_GATEWAY
    error_code = "tool_adapter_error"


class AgentExecutionError(MeshPilotError):
    """Raised when a LangGraph agent node fails irrecoverably."""

    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code = "agent_execution_error"


def _error_body(exc: MeshPilotError) -> dict:
    return {
        "error": {
            "code": exc.error_code,
            "message": exc.message,
            "details": exc.details,
        }
    }


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(MeshPilotError)
    async def meshpilot_error_handler(request: Request, exc: MeshPilotError) -> JSONResponse:
        logger.warning(
            "domain_error",
            path=request.url.path,
            error_code=exc.error_code,
            message=exc.message,
        )
        return JSONResponse(status_code=exc.status_code, content=_error_body(exc))

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        """
        FastAPI/Pydantic's own request-validation failures (bad email
        format, missing required field, etc.) bypass our
        MeshPilotError hierarchy entirely and would otherwise return
        `{"detail": [...]}` instead of the `{"error": {...}}` shape
        every other error uses — which the frontend's ApiError parsing
        expects. Normalizing it here means every 4xx/5xx from this API
        has one consistent shape.
        """
        logger.warning("validation_error", path=request.url.path, errors=exc.errors())
        first_error = exc.errors()[0] if exc.errors() else {}
        field = ".".join(str(p) for p in first_error.get("loc", []) if p != "body")
        message = f"{field}: {first_error.get('msg')}" if field else first_error.get("msg", "Invalid request.")
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": {
                    "code": "validation_error",
                    "message": message,
                    "details": {"errors": exc.errors()},
                }
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.error(
            "unhandled_exception",
            path=request.url.path,
            exc_info=exc,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": {
                    "code": "internal_error",
                    "message": "An unexpected error occurred.",
                    "details": {},
                }
            },
        )
