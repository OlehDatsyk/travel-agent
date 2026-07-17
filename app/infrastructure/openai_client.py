"""Thin wrapper around the OpenAI Python SDK's Responses API.

Isolating all direct SDK usage in this module means the rest of the
application (application layer, API layer) never imports ``openai``
directly, which keeps the codebase easy to test and to migrate if the SDK
changes.
"""

from __future__ import annotations

from typing import Any

from openai import AsyncOpenAI

from app.config import Settings
from app.domain.exceptions import ConfigurationError
from app.logging_config import get_logger

logger = get_logger(__name__)


class OpenAIResponsesClient:
    """Wraps ``AsyncOpenAI().responses`` with sane defaults and logging."""

    def __init__(self, settings: Settings) -> None:
        if not settings.openai_api_key:
            raise ConfigurationError(
                "OPENAI_API_KEY is not set. Add it to your .env file before using the agent."
            )
        self._settings = settings
        self._client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            timeout=settings.openai_request_timeout,
        )

    async def create_response(
        self,
        *,
        input_items: list[dict[str, Any]] | str,
        tools: list[dict[str, Any]] | None = None,
        previous_response_id: str | None = None,
        instructions: str | None = None,
    ) -> Any:
        """Create a Response, optionally continuing a prior conversation.

        Parameters
        ----------
        input_items:
            Either a plain string (first user turn) or a list of Responses
            API input items (e.g. function_call_output items when returning
            tool results).
        tools:
            OpenAI function-tool definitions available for this turn.
        previous_response_id:
            When set, OpenAI continues the conversation server-side, giving
            the agent memory of prior turns without us resending full
            history.
        instructions:
            System-level instructions. Only needs to be sent on the first
            turn of a conversation chain; subsequent turns inherit it via
            ``previous_response_id``.
        """
        logger.debug(
            "Creating OpenAI response (has_previous=%s, tools=%s)",
            bool(previous_response_id),
            [t.get("name") for t in (tools or [])],
        )

        kwargs: dict[str, Any] = {
            "model": self._settings.openai_model,
            "input": input_items,
            "max_output_tokens": self._settings.openai_max_output_tokens,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"
        if previous_response_id:
            kwargs["previous_response_id"] = previous_response_id
        if instructions:
            kwargs["instructions"] = instructions

        response = await self._client.responses.create(**kwargs)
        logger.debug("Received OpenAI response id=%s", getattr(response, "id", "?"))
        return response

    async def close(self) -> None:
        """Release underlying HTTP resources held by the SDK client."""
        await self._client.close()
