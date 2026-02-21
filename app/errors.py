import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.schemas.error import ErrorResponse

logger = logging.getLogger("weather_api.errors")


class AppError(Exception):
    error_code = "app_error"
    status_code = 500

    def __init__(self, message: str, detail: dict[str, Any] | list[Any] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.detail = detail


class UnknownCityError(AppError):
    error_code = "unknown_city"
    status_code = 400


class CityNotFoundError(AppError):
    error_code = "city_not_found"
    status_code = 404


class ExternalAPIError(AppError):
    error_code = "external_api_error"
    status_code = 502


class InvalidParameterError(AppError):
    error_code = "invalid_parameter"
    status_code = 400


def _error_response(error: str, message: str, detail: dict[str, Any] | list[Any] | None = None) -> dict[str, Any]:
    return ErrorResponse(error=error, message=message, detail=detail).model_dump()


def _log_app_error(request: Request, exc: AppError) -> None:
    logger.error(
        "app_error error=%s status=%s path=%s message=%s detail=%s",
        exc.error_code,
        exc.status_code,
        request.url.path,
        exc.message,
        exc.detail,
    )


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    _log_app_error(request, exc)
    return JSONResponse(
        status_code=exc.status_code,
        content=_error_response(error=exc.error_code, message=exc.message, detail=exc.detail),
    )


async def request_validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    detail = exc.errors()
    logger.warning(
        "request_validation_error path=%s detail=%s",
        request.url.path,
        detail,
    )
    return JSONResponse(
        status_code=422,
        content=_error_response(
            error="request_validation_error",
            message="request validation failed",
            detail=detail,
        ),
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(RequestValidationError, request_validation_error_handler)
