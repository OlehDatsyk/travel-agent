"""Core domain entities and value objects.

These are plain, framework-agnostic dataclasses. Pydantic request/response
schemas used by the API layer are defined separately in ``app/api/schemas.py``
and are converted to/from these entities at the boundary.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any


class MessageRole(str, Enum):
    """Role of a message within a conversation."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


@dataclass(slots=True)
class ChatMessage:
    """A single message exchanged in a conversation."""

    role: MessageRole
    content: str
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(slots=True)
class ToolInvocation:
    """Record of a single tool call made by the agent during a turn."""

    tool_name: str
    arguments: dict[str, Any]
    result: dict[str, Any]
    call_id: str


@dataclass(slots=True)
class ConversationSession:
    """In-memory representation of an ongoing conversation with the agent."""

    session_id: str
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    last_active_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    last_response_id: str | None = None
    messages: list[ChatMessage] = field(default_factory=list)

    def touch(self) -> None:
        self.last_active_at = datetime.now(UTC)

    def add_message(self, role: MessageRole, content: str) -> None:
        self.messages.append(ChatMessage(role=role, content=content))
        self.touch()


@dataclass(slots=True)
class AgentTurnResult:
    """Result of running the agent for a single user turn."""

    session_id: str
    reply: str
    response_id: str
    tool_invocations: list[ToolInvocation] = field(default_factory=list)
