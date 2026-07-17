"""Agent orchestration service.

Implements the core agentic loop against the OpenAI Responses API:

1. Send the user's message (plus system instructions on the first turn, and
   ``previous_response_id`` on subsequent turns for memory) along with the
   available tool definitions.
2. If the model requests one or more tool calls, execute them concurrently
   against the :class:`~app.application.tool_registry.ToolRegistry`.
3. Send the tool results back to the model, referencing the same response
   chain, and repeat until the model returns a final text answer or the
   configured iteration limit is reached.

This is the "Planning", "Reasoning", "Tool Calling" and "Memory" skills of
the agent working together.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

from app.application.memory_service import MemoryService
from app.application.prompts import SYSTEM_INSTRUCTIONS
from app.application.tool_registry import ToolRegistry
from app.config import Settings
from app.domain.entities import AgentTurnResult, ToolInvocation
from app.domain.exceptions import AgentExecutionError, ToolExecutionError
from app.infrastructure.openai_client import OpenAIResponsesClient
from app.logging_config import get_logger

logger = get_logger(__name__)


class AgentService:
    """Coordinates the LLM, tools, and conversation memory for one user turn."""

    def __init__(
        self,
        settings: Settings,
        openai_client: OpenAIResponsesClient,
        tool_registry: ToolRegistry,
        memory_service: MemoryService,
    ) -> None:
        self._settings = settings
        self._openai_client = openai_client
        self._tool_registry = tool_registry
        self._memory_service = memory_service

    async def handle_user_message(self, session_id: str | None, message: str) -> AgentTurnResult:
        """Run the full agent loop for a single user message and return the result."""
        session = await self._memory_service.get_or_create(session_id)
        logger.info("Handling message for session=%s", session.session_id)

        tool_defs = self._tool_registry.openai_function_definitions()
        is_first_turn = session.last_response_id is None

        response = await self._openai_client.create_response(
            input_items=message,
            tools=tool_defs,
            previous_response_id=session.last_response_id,
            instructions=SYSTEM_INSTRUCTIONS if is_first_turn else None,
        )

        tool_invocations: list[ToolInvocation] = []
        iterations = 0
        max_iterations = self._settings.agent_max_tool_iterations

        while True:
            function_calls = self._extract_function_calls(response)
            if not function_calls:
                break

            iterations += 1
            if iterations > max_iterations:
                logger.warning(
                    "Session %s exceeded max tool iterations (%s)", session.session_id, max_iterations
                )
                raise AgentExecutionError(
                    "The agent made too many consecutive tool calls without reaching an answer."
                )

            logger.info(
                "Session %s: executing %d tool call(s) [%s]",
                session.session_id,
                len(function_calls),
                ", ".join(fc["name"] for fc in function_calls),
            )

            outputs = await asyncio.gather(
                *(self._execute_tool_call(fc) for fc in function_calls)
            )

            for _result, invocation in outputs:
                tool_invocations.append(invocation)

            function_call_outputs = [
                {
                    "type": "function_call_output",
                    "call_id": fc["call_id"],
                    "output": json.dumps(result, default=str),
                }
                for fc, (result, _invocation) in zip(function_calls, outputs, strict=True)
            ]

            response = await self._openai_client.create_response(
                input_items=function_call_outputs,
                tools=tool_defs,
                previous_response_id=response.id,
            )

        reply_text = self._extract_output_text(response)
        await self._memory_service.record_turn(
            session.session_id,
            user_message=message,
            assistant_reply=reply_text,
            response_id=response.id,
        )

        return AgentTurnResult(
            session_id=session.session_id,
            reply=reply_text,
            response_id=response.id,
            tool_invocations=tool_invocations,
        )

    async def _execute_tool_call(
        self, function_call: dict[str, Any]
    ) -> tuple[dict[str, Any], ToolInvocation]:
        tool_name = function_call["name"]
        call_id = function_call["call_id"]
        try:
            arguments = json.loads(function_call["arguments"] or "{}")
        except json.JSONDecodeError as exc:
            logger.warning("Malformed tool arguments for %s: %s", tool_name, exc)
            arguments = {}

        tool = self._tool_registry.get(tool_name)
        if tool is None:
            result = {"error": f"Unknown tool '{tool_name}'."}
            logger.warning(result["error"])
            return result, ToolInvocation(tool_name=tool_name, arguments=arguments, result=result, call_id=call_id)

        try:
            result = await tool.execute(**arguments)
        except ToolExecutionError as exc:
            logger.warning("Tool '%s' raised ToolExecutionError: %s", tool_name, exc)
            result = {"error": str(exc)}
        except Exception as exc:  # noqa: BLE001 - tool failures must never crash the agent loop
            logger.exception("Unexpected error executing tool '%s'", tool_name)
            result = {"error": f"Unexpected error running '{tool_name}': {exc}"}

        invocation = ToolInvocation(tool_name=tool_name, arguments=arguments, result=result, call_id=call_id)
        return result, invocation

    @staticmethod
    def _extract_function_calls(response: Any) -> list[dict[str, Any]]:
        """Pull all ``function_call`` items out of a Responses API result."""
        calls: list[dict[str, Any]] = []
        for item in getattr(response, "output", []) or []:
            item_type = getattr(item, "type", None)
            if item_type == "function_call":
                calls.append(
                    {
                        "name": getattr(item, "name", ""),
                        "call_id": getattr(item, "call_id", ""),
                        "arguments": getattr(item, "arguments", "{}"),
                    }
                )
        return calls

    @staticmethod
    def _extract_output_text(response: Any) -> str:
        """Extract the final assistant text from a Responses API result."""
        text = getattr(response, "output_text", None)
        if text:
            return text.strip()

        # Fallback: manually walk the output items if output_text is unavailable.
        chunks: list[str] = []
        for item in getattr(response, "output", []) or []:
            if getattr(item, "type", None) == "message":
                for content in getattr(item, "content", []) or []:
                    if getattr(content, "type", None) == "output_text":
                        chunks.append(getattr(content, "text", ""))
        return "\n".join(chunks).strip() or "I wasn't able to generate a response. Please try again."
