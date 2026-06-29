from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import admin, analysis, chat, conversations, documents, health
from app.core.config import settings
from app.db.session import dispose_engine


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    """FastAPI startup/shutdown hook for application-wide resources."""

    yield
    await dispose_engine()


app = FastAPI(
    title="AI Operations Hub API",
    version="0.1.0",
    default_response_class=ORJSONResponse,
    lifespan=lifespan,
)

# CORS allows the Next.js frontend to call the API during local development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers keep each API area small and independently testable.
app.include_router(health.router)
app.include_router(chat.router, prefix="/chat", tags=["chat"])
app.include_router(conversations.router, prefix="/conversations", tags=["conversations"])
app.include_router(documents.router, prefix="/documents", tags=["documents"])
app.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
app.include_router(admin.router, prefix="/agent-runs", tags=["observability"])
app.mount(
    "/analysis-artifacts",
    StaticFiles(directory=str(settings.analysis_output_dir)),
    name="analysis-artifacts",
)
