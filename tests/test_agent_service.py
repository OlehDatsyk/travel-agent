"""Tests for AgentService's planning + tool-calling loop.

The OpenAI client is fully mocked so these tests never make network calls.
"""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any

import pytest

from app.application.agent_service import AgentService
from app.application.memory_service import MemoryService
from app.config import Settings
from app.domain.ports import Tool


class _EchoTool(Tool):
    name = "echo_tool"
    description = "Echoes back its input."

    @property
    def parameters_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {"value": {"type": "string"}},
            "required": ["value"],
            "additionalProperties": False,
        }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        return {"echoed": kwargs["value"]}


class _FakeToolRegistry:
    def __init__(self) -> None:
        self._tool = _EchoTool()

    def get(self, name: str) -> Tool | None:
        return self._tool if name == self._tool.name else None

    def openai_function_definitions(self) -> list[dict]:
        return [self._tool.as_openai_function()]


def _make_message_response(response_id: str, text: str) -> SimpleNamespace:
    return SimpleNamespace(id=response_id, output=[], output_text=text)


def _make_function_call_response(response_id: str, call_id: str, tool_name: str, arguments: dict) -> SimpleNamespace:
    call_item = SimpleNamespace(
        type="function_call",
        name=tool_name,
        call_id=call_id,
        arguments=json.dumps(arguments),
    )
    return SimpleNamespace(id=response_id, output=[call_item], output_text=None)


class _FakeOpenAIClient:
    """Returns a scripted sequence of responses, one per call."""

    def __init__(self, responses: list[SimpleNamespace]) -> None:
        self._responses = list(responses)
        self.calls: list[dict[str, Any]] = []

    async def create_response(self, **kwargs: Any) -> SimpleNamespace:
        self.calls.append(kwargs)
        return self._responses.pop(0)


@pytest.mark.asyncio
async def test_agent_executes_tool_then_returns_final_reply() -> None:
    settings = Settings(openai_api_key="test-key")
    fake_client = _FakeOpenAIClient(
        [
            _make_function_call_response("resp_1", "call_1", "echo_tool", {"value": "hello"}),
            _make_message_response("resp_2", "The tool said: hello"),
        ]
    )
    memory = MemoryService()
    agent = AgentService(
        settings=settings,
        openai_client=fake_client,  # type: ignore[arg-type]
        tool_registry=_FakeToolRegistry(),  # type: ignore[arg-type]
        memory_service=memory,
    )

    result = await agent.handle_user_message(None, "please echo hello")

    assert result.reply == "The tool said: hello"
    assert len(result.tool_invocations) == 1
    assert result.tool_invocations[0].tool_name == "echo_tool"
    assert result.tool_invocations[0].result == {"echoed": "hello"}

    # Second OpenAI call should submit the tool's output, chained via previous_response_id.
    second_call = fake_client.calls[1]
    assert second_call["previous_response_id"] == "resp_1"
    assert second_call["input_items"][0]["call_id"] == "call_1"


@pytest.mark.asyncio
async def test_agent_returns_direct_reply_without_tool_calls() -> None:
    settings = Settings(openai_api_key="test-key")
    fake_client = _FakeOpenAIClient([_make_message_response("resp_1", "Hi there!")])
    memory = MemoryService()
    agent = AgentService(
        settings=settings,
        openai_client=fake_client,  # type: ignore[arg-type]
        tool_registry=_FakeToolRegistry(),  # type: ignore[arg-type]
        memory_service=memory,
    )

    result = await agent.handle_user_message(None, "hello")

    assert result.reply == "Hi there!"
    assert result.tool_invocations == []

    session = await memory.get_session(result.session_id)
    assert session.last_response_id == "resp_1"
    assert len(session.messages) == 2  # user + assistant
