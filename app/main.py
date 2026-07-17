"""FastAPI application entrypoint.

Run locally with:

    uvicorn app.main:app --reload

or simply:

    python -m app.main
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app import __version__
from app.api.routes import agent, health, sessions
from app.application.agent_service import AgentService
from app.application.memory_service import MemoryService
from app.application.tool_registry import ToolRegistry
from app.config import get_settings
from app.domain.exceptions import ConfigurationError
from app.infrastructure.http_client import close_http_client
from app.infrastructure.openai_client import OpenAIResponsesClient
from app.logging_config import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)

STATIC_DIR = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Construct and tear down process-wide singletons around the app's lifetime."""
    settings = get_settings()
    logger.info("Starting %s (env=%s)", settings.app_name, settings.app_env)

    app.state.tool_registry = ToolRegistry(settings)
    app.state.memory_service = MemoryService(ttl_minutes=settings.session_ttl_minutes)

    if settings.openai_api_key:
        openai_client = OpenAIResponsesClient(settings)
        app.state.agent_service = AgentService(
            settings=settings,
            openai_client=openai_client,
            tool_registry=app.state.tool_registry,
            memory_service=app.state.memory_service,
        )
        app.state.openai_client = openai_client
    else:
        logger.warning(
            "OPENAI_API_KEY is not set. The API will start, but /api/v1/agent/chat will return "
            "503 until you configure it in your .env file."
        )
        app.state.agent_service = _UnconfiguredAgentService()
        app.state.openai_client = None

    yield

    logger.info("Shutting down %s", settings.app_name)
    if app.state.openai_client is not None:
        await app.state.openai_client.close()
    await close_http_client()


class _UnconfiguredAgentService:
    """Stand-in agent service used when no OpenAI API key is configured.

    Lets the server start (health checks, static UI, docs all work) while
    giving a clear, actionable error the moment the chat endpoint is used.
    """

    async def handle_user_message(self, *_args: object, **_kwargs: object) -> None:
        raise ConfigurationError(
            "OPENAI_API_KEY is not configured. Add it to your .env file and restart the server."
        )


def create_app() -> FastAPI:
    """Application factory."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        description=(
            "An AI travel agent built with FastAPI and the OpenAI Responses API. "
            "Provides trip planning, destination comparison, budget optimization, "
            "packing suggestions, weather analysis, itineraries, restaurant suggestions, "
            "and local attraction recommendations via tool-calling."
        ),
        version=__version__,
        lifespan=lifespan,
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(agent.router)
    app.include_router(sessions.router)

    if STATIC_DIR.exists():
        app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )
