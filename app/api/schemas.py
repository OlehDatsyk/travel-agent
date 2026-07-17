"""Pydantic v2 schemas for API requests and responses.

These are intentionally kept separate from the domain entities in
``app/domain/entities.py`` so the HTTP contract can evolve independently of
the internal domain model.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    """Incoming chat message from a client."""

    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(
        ..., min_length=1, max_length=4000, description="The traveler's message to the agent."
    )
    session_id: str | None = Field(
        default=None,
        description="Existing session id to continue a conversation. Omit to start a new one.",
    )


class ToolInvocationResponse(BaseModel):
    """A single tool call made by the agent while producing a reply."""

    tool_name: str
    arguments: dict
    result: dict


class ChatResponse(BaseModel):
    """Agent's reply to a chat message."""

    session_id: str
    reply: str
    tool_calls: list[ToolInvocationResponse] = Field(default_factory=list)


class SessionSummary(BaseModel):
    """Lightweight summary of a conversation session."""

    session_id: str
    created_at: datetime
    last_active_at: datetime
    message_count: int


class MessageOut(BaseModel):
    """A single message within a session transcript."""

    role: str
    content: str
    created_at: datetime


class SessionDetail(SessionSummary):
    """Full session detail including transcript."""

    messages: list[MessageOut]


class HealthResponse(BaseModel):
    """Health check payload."""

    status: str
    app_name: str
    version: str
    environment: str
    openai_configured: bool


class ErrorResponse(BaseModel):
    """Standard error payload returned by the API."""

    error: str
    detail: str | None = None
