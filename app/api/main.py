from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.dependencies import get_app_config
from app.api.routes import router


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

app.include_router(router)
