"""Port interfaces (abstract contracts) for the domain layer.

Following Clean Architecture / hexagonal architecture, the domain defines
*what* it needs (a ``Tool`` that can be described to the LLM and executed),
while ``app/infrastructure`` provides the concrete *how* (calling a weather
API, a maps API, etc). The application layer only ever depends on these
abstractions, never on concrete infrastructure classes.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class Tool(ABC):
    """Abstract base class for a single agent-callable tool.

    Every tool exposes:
      * ``name`` - a unique, stable identifier used in the OpenAI function
        schema and referenced in tool-call responses.
      * ``description`` - a natural language description the LLM uses to
        decide when to call the tool.
      * ``parameters_schema`` - a JSON Schema describing the tool's
        arguments, following the OpenAI function-calling format.
      * ``execute`` - the actual (synchronous) side-effect-free computation
        or external API call.
    """

    name: str
    description: str

    @property
    @abstractmethod
    def parameters_schema(self) -> dict[str, Any]:
        """Return the JSON Schema for this tool's parameters."""
        raise NotImplementedError

    @abstractmethod
    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        """Execute the tool and return a JSON-serializable result dict."""
        raise NotImplementedError

    def as_openai_function(self) -> dict[str, Any]:
        """Return this tool's definition in OpenAI Responses API tool format."""
        return {
            "type": "function",
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters_schema,
            "strict": False,
        }
