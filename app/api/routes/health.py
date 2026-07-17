"""Health check endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app import __version__
from app.api.deps import get_app_settings
from app.api.schemas import HealthResponse
from app.config import Settings

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse, summary="Health check")
async def health_check(settings: Settings = Depends(get_app_settings)) -> HealthResponse:
    """Return basic service health and configuration status.

    Does not expose secret values - only whether the OpenAI API key has been
    configured, which is useful for beginners debugging setup issues.
    """
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        version=__version__,
        environment=settings.app_env,
        openai_configured=bool(settings.openai_api_key),
    )
