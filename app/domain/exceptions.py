"""Domain-level exceptions.

Keeping these separate from HTTP concerns allows the API layer to translate
them into appropriate HTTP status codes without leaking framework details
into the domain/application layers.
"""

from __future__ import annotations


class TravelAgentError(Exception):
    """Base class for all application-specific errors."""


class ConfigurationError(TravelAgentError):
    """Raised when required configuration (e.g. an API key) is missing."""


class ToolExecutionError(TravelAgentError):
    """Raised when a tool fails to execute successfully."""

    def __init__(self, tool_name: str, message: str) -> None:
        self.tool_name = tool_name
        super().__init__(f"Tool '{tool_name}' failed: {message}")


class SessionNotFoundError(TravelAgentError):
    """Raised when a referenced conversation session does not exist."""

    def __init__(self, session_id: str) -> None:
        self.session_id = session_id
        super().__init__(f"Session '{session_id}' was not found or has expired.")


class AgentExecutionError(TravelAgentError):
    """Raised when the agent orchestration loop fails irrecoverably."""
