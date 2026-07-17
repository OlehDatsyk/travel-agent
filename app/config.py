"""Centralized application configuration.

All runtime configuration is loaded from environment variables (optionally via
a local ``.env`` file). This module exposes a single cached ``Settings``
instance through :func:`get_settings`, so the rest of the codebase never
reads ``os.environ`` directly.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly typed application settings.

    Values are read from environment variables (case-insensitive) and, if
    present, from a ``.env`` file in the project root.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Application ---------------------------------------------------
    app_name: str = Field(default="Travel Agent", description="Human readable app name.")
    app_env: Literal["development", "production", "testing"] = Field(
        default="development", description="Deployment environment."
    )
    debug: bool = Field(default=True, description="Enable verbose debug behavior.")
    host: str = Field(default="127.0.0.1", description="Host interface to bind the server to.")
    port: int = Field(default=8000, description="Port to run the HTTP server on.")
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO", description="Root logging level."
    )
    cors_allow_origins: str = Field(
        default="*",
        description="Comma-separated list of allowed CORS origins ('*' for all).",
    )

    # --- OpenAI ----------------------------------------------------------
    openai_api_key: str = Field(default="", description="OpenAI API key used for the Responses API.")
    openai_model: str = Field(
        default="gpt-4.1-mini",
        description="OpenAI model used to power the travel agent.",
    )
    openai_max_output_tokens: int = Field(
        default=1200, ge=64, le=32000, description="Maximum tokens the model may generate per turn."
    )
    openai_request_timeout: float = Field(
        default=60.0, gt=0, description="Timeout (seconds) for OpenAI API requests."
    )
    agent_max_tool_iterations: int = Field(
        default=6, ge=1, le=20, description="Maximum tool-calling loops per user turn (prevents runaway loops)."
    )

    # --- Optional external tool providers --------------------------------
    # These are all optional. If unset, the corresponding tool falls back to
    # a deterministic, clearly-labeled offline/mock data provider so the
    # application remains fully runnable with only an OpenAI API key.
    openweather_api_key: str = Field(
        default="", description="Optional OpenWeatherMap API key for enhanced weather data."
    )
    exchangerate_api_key: str = Field(
        default="", description="Optional exchangerate.host API key (works keyless by default)."
    )

    # --- Session / memory --------------------------------------------------
    session_ttl_minutes: int = Field(
        default=120, ge=1, description="How long an in-memory conversation session is retained."
    )

    @field_validator("openai_api_key")
    @classmethod
    def _warn_if_missing(cls, value: str) -> str:
        # Intentionally not raising here: the app should still start (e.g. for
        # docs/health checks) and fail loudly only when the agent is invoked.
        return value

    @property
    def cors_origins_list(self) -> list[str]:
        """Return the configured CORS origins as a list."""
        if self.cors_allow_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_allow_origins.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached, process-wide :class:`Settings` instance."""
    return Settings()
