import logging
from typing import Any

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.domain.exceptions import DomainException

logger = logging.getLogger(__name__)


def _error_response(
    status_code: int,
    message: str,
    code: str,
    detail: Any = None,
) -> JSONResponse:
    body = {
        "success": False,
        "error": {
            "code": code,
            "message": message,
        },
    }
    if detail is not None:
        body["detail"] = detail
    return JSONResponse(status_code=status_code, content=body)


async def domain_exception_handler(
    request: Request, exc: DomainException
) -> JSONResponse:
    message = getattr(exc, "message", str(exc))
    return _error_response(
        status_code=status.HTTP_400_BAD_REQUEST,
        message=message,
        code="DOMAIN_ERROR",
    )


async def http_exception_handler(request: Request, exc) -> JSONResponse:
    detail = getattr(exc, "detail", str(exc))
    message = detail if isinstance(detail, str) else "Error de solicitud"
    extra = None if isinstance(detail, str) else detail
    return _error_response(
        status_code=exc.status_code,
        message=message,
        code="HTTP_ERROR",
        detail=extra,
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return _error_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Error de validación en los datos enviados",
        code="VALIDATION_ERROR",
        detail=exc.errors(),
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Error no controlado: %s", exc, exc_info=True)
    return _error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="Error interno del servidor. Por favor intente más tarde.",
        code="INTERNAL_ERROR",
    )


def register_exception_handlers(app) -> None:
    app.add_exception_handler(DomainException, domain_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    # HTTPException: FastAPI lo usa internamente; manejamos para formato unificado
    from fastapi import HTTPException
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
