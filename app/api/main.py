import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, Request
from starlette.concurrency import run_in_threadpool

from app.api.dependencies import get_app_config
from app.api.errors import register_exception_handlers
from app.api.routes import router
from app.config import get_required_env
from app.database import create_api_request, update_api_request


PROMPT_VERSION = "v1"


def get_model_version() -> str | None:
    """Return the configured model name without exposing the API key."""

    try:
        return get_required_env("OPENROUTER_MODEL")
    except RuntimeError:
        return None


def determine_error_category(status_code: int) -> str | None:
    """Map HTTP status codes to stable observability categories."""

    if status_code == 422:
        return "validation_error"

    if status_code == 404:
        return "document_not_found"

    if status_code == 503:
        return "provider_failure"

    if status_code >= 500:
        return "internal_error"

    return None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize API-level dependencies during application startup."""

    app.state.config = get_app_config()

    yield


app = FastAPI(
    title="Enterprise AI RAG API",
    version="1.0.0",
    description="API for enterprise document ingestion and grounded question answering.",
    lifespan=lifespan,
)


@app.middleware("http")
async def request_observability_middleware(
    request: Request,
    call_next,
):
    """Trace API requests and persist request-level observability data."""

    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())

    request.state.request_id = request_id

    started_at = datetime.now(timezone.utc).isoformat()
    start_time = time.perf_counter()

    model_version = None
    prompt_version = None

    if request.url.path == "/ask":
        model_version = get_model_version()
        prompt_version = PROMPT_VERSION

    try:
        await run_in_threadpool(
            create_api_request,
            request_id,
            request.url.path,
            started_at,
            model_version,
            prompt_version,
        )
    except Exception:
        # Observability failures must not break the API request.
        pass

    try:
        response = await call_next(request)
    except Exception:
        latency_ms = int((time.perf_counter() - start_time) * 1000)

        try:
            await run_in_threadpool(
                update_api_request,
                request_id,
                latency_ms,
                "failed",
                "internal_error",
            )
        except Exception:
            pass

        raise

    latency_ms = int((time.perf_counter() - start_time) * 1000)

    error_category = determine_error_category(response.status_code)

    if error_category is None:
        outcome = "success"
    else:
        outcome = "failed"

    if request.url.path == "/ask" and response.status_code == 200:
        outcome = "answered"

    try:
        await run_in_threadpool(
            update_api_request,
            request_id,
            latency_ms,
            outcome,
            error_category,
        )
    except Exception:
        # Observability failures must not change the API response.
        pass

    response.headers["X-Request-ID"] = request_id

    return response


register_exception_handlers(app)

app.include_router(router)