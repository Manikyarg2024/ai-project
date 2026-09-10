from fastapi import FastAPI, HTTPException, Request
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class ProviderError(Exception):
    """Raised when the external model provider fails."""


def error_response(
    request: Request,
    status_code: int,
    error_code: str,
    message: str,
) -> JSONResponse:
    """Create a consistent and safe API error response."""

    request_id = getattr(request.state, "request_id", "unknown")

    return JSONResponse(
        status_code=status_code,
        content={
            "request_id": request_id,
            "error_code": error_code,
            "message": message,
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register consistent API exception handlers."""

    @app.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request,
        exc: HTTPException,
    ) -> JSONResponse:
        if exc.status_code == 404:
            error_code = "DOCUMENT_NOT_FOUND"
            message = "The requested document was not found."
        elif exc.status_code == 400:
            error_code = "BAD_REQUEST"
            message = "The request could not be processed."
        else:
            error_code = "HTTP_ERROR"
            message = "The request could not be completed."

        return error_response(
            request=request,
            status_code=exc.status_code,
            error_code=error_code,
            message=message,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        return error_response(
            request=request,
            status_code=422,
            error_code="VALIDATION_ERROR",
            message="The request contains invalid input.",
        )

    @app.exception_handler(FileNotFoundError)
    async def file_not_found_exception_handler(
        request: Request,
        exc: FileNotFoundError,
    ) -> JSONResponse:
        return error_response(
            request=request,
            status_code=404,
            error_code="DOCUMENT_NOT_FOUND",
            message="The requested document or folder was not found.",
        )

    @app.exception_handler(ProviderError)
    async def provider_exception_handler(
        request: Request,
        exc: ProviderError,
    ) -> JSONResponse:
        return error_response(
            request=request,
            status_code=503,
            error_code="PROVIDER_FAILURE",
            message="The model provider is temporarily unavailable.",
        )

    @app.exception_handler(Exception)
    async def internal_exception_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        return error_response(
            request=request,
            status_code=500,
            error_code="INTERNAL_ERROR",
            message="An unexpected internal error occurred.",
        )