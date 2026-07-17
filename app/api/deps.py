"""FastAPI dependency-injection providers.

Long-lived singletons (settings, tool registry, memory service, OpenAI
client, agent service) are created once at application startup and stored
on ``app.state``. These dependency functions simply retrieve them from the
current request's application state, giving each route type-safe access via
``Depends(...)`` without global mutable module state.
"""

from __future__ import annotations

from fastapi import Request

from app.application.agent_service import AgentService
from app.application.memory_service import MemoryService
from app.application.tool_registry import ToolRegistry
from app.config import Settings, get_settings


def get_app_settings() -> Settings:
    return get_settings()


def get_tool_registry(request: Request) -> ToolRegistry:
    return request.app.state.tool_registry


def get_memory_service(request: Request) -> MemoryService:
    return request.app.state.memory_service


def get_agent_service(request: Request) -> AgentService:
    return request.app.state.agent_service
