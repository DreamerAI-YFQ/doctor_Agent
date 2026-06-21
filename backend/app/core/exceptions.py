from typing import Optional, Any
from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from starlette.requests import Request
from starlette.responses import Response
import structlog

logger = structlog.get_logger()


class XiyangBaseException(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: Optional[Any] = None,
    ):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details
        super().__init__(self.message)


class AuthenticationError(XiyangBaseException):
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(code="AUTH_ERROR", message=message, status_code=status.HTTP_401_UNAUTHORIZED)


class AuthorizationError(XiyangBaseException):
    def __init__(self, message: str = "Not authorized"):
        super().__init__(code="FORBIDDEN", message=message, status_code=status.HTTP_403_FORBIDDEN)


class NotFoundError(XiyangBaseException):
    def __init__(self, resource: str = "Resource"):
        super().__init__(code="NOT_FOUND", message=f"{resource} not found", status_code=status.HTTP_404_NOT_FOUND)


class ValidationError(XiyangBaseException):
    def __init__(self, message: str = "Validation failed", details: Any = None):
        super().__init__(code="VALIDATION_ERROR", message=message, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, details=details)


class DatabaseError(XiyangBaseException):
    def __init__(self, message: str = "Database operation failed"):
        super().__init__(code="DB_ERROR", message=message, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ExternalServiceError(XiyangBaseException):
    def __init__(self, service: str, message: str = "External service unavailable"):
        super().__init__(code="SERVICE_ERROR", message=f"{service}: {message}", status_code=status.HTTP_503_SERVICE_UNAVAILABLE)


async def xiangyi_exception_handler(request: Request, exc: XiyangBaseException) -> JSONResponse:
    logger.warning(
        "exception_raised",
        code=exc.code,
        message=exc.message,
        path=request.url.path,
        details=exc.details,
    )

    content = {
        "error": {
            "code": exc.code,
            "message": exc.message,
        }
    }
    if exc.details:
        content["error"]["details"] = exc.details

    return JSONResponse(status_code=exc.status_code, content=content)


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("unhandled_exception", path=request.url.path, exc=str(exc))

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An internal error occurred",
            }
        },
    )
