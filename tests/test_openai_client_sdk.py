"""OpenAIResponsesClient through the real OpenAI SDK, HTTP served by a mock transport.

test_agent_service.py uses a scripted fake client, so these are the tests
that notice when the pinned SDK and the Responses API calls disagree.
"""

from __future__ import annotations

import json
from typing import Any

import httpx
from openai import AsyncOpenAI

from app.application.agent_service import AgentService
from app.application.memory_service import MemoryService
from app.config import Settings
from app.infrastructure.openai_client import OpenAIResponsesClient
from tests.test_agent_service import _FakeToolRegistry


def _response(response_id: str, output: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "id": response_id,
        "object": "response",
        "created_at": 0,
        "status": "completed",
        "model": "gpt-4o-mini",
        "output": output,
        "parallel_tool_calls": True,
        "tool_choice": "auto",
        "tools": [],
    }


def _message(text: str) -> dict[str, Any]:
    return {
        "type": "message",
        "id": "msg_1",
        "status": "completed",
        "role": "assistant",
        "content": [{"type": "output_text", "text": text, "annotations": []}],
    }


def _client(settings: Settings, handler) -> OpenAIResponsesClient:
    client = OpenAIResponsesClient(settings)
    client._client = AsyncOpenAI(  # swap in the mock transport
        api_key="sk-test",
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
        max_retries=0,
    )
    return client


async def test_agent_tool_round_trip_over_the_responses_api() -> None:
    settings = Settings(openai_api_key="sk-test")
    bodies: list[dict[str, Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/responses"
        body = json.loads(request.content)
        bodies.append(body)
        if len(bodies) == 1:
            call = {
                "type": "function_call",
                "id": "fc_1",
                "call_id": "call_1",
                "name": "echo_tool",
                "arguments": '{"value": "hello"}',
                "status": "completed",
            }
            return httpx.Response(200, json=_response("resp_1", [call]))
        return httpx.Response(200, json=_response("resp_2", [_message("The tool said: hello")]))

    agent = AgentService(
        settings=settings,
        openai_client=_client(settings, handler),
        tool_registry=_FakeToolRegistry(),  # type: ignore[arg-type]
        memory_service=MemoryService(),
    )
    result = await agent.handle_user_message(None, "please echo hello")

    assert result.reply == "The tool said: hello"
    assert result.response_id == "resp_2"
    assert result.tool_invocations[0].result == {"echoed": "hello"}

    first, second = bodies
    assert first["input"] == "please echo hello"
    assert first["tools"][0]["name"] == "echo_tool"
    assert first["max_output_tokens"] == settings.openai_max_output_tokens
    assert second["previous_response_id"] == "resp_1"
    assert second["input"] == [
        {"type": "function_call_output", "call_id": "call_1", "output": '{"echoed": "hello"}'}
    ]
