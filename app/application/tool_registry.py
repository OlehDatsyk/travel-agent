"""Tool registry.

Central place where every concrete :class:`~app.domain.ports.Tool` is
instantiated and made available to the agent by name. Adding a new tool to
the agent only requires implementing it and registering it here.
"""

from __future__ import annotations

from app.config import Settings
from app.domain.ports import Tool
from app.infrastructure.tools.currency_tool import CurrencyTool
from app.infrastructure.tools.flight_tool import FlightInformationTool
from app.infrastructure.tools.hotel_tool import HotelRecommendationTool
from app.infrastructure.tools.maps_tool import MapsTool
from app.infrastructure.tools.weather_tool import WeatherTool


class ToolRegistry:
    """Holds all tools available to the agent, keyed by tool name."""

    def __init__(self, settings: Settings) -> None:
        tools: list[Tool] = [
            WeatherTool(settings),
            MapsTool(),
            CurrencyTool(),
            HotelRecommendationTool(),
            FlightInformationTool(),
        ]
        self._tools: dict[str, Tool] = {tool.name: tool for tool in tools}

    @property
    def tools(self) -> list[Tool]:
        return list(self._tools.values())

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name)

    def openai_function_definitions(self) -> list[dict]:
        return [tool.as_openai_function() for tool in self._tools.values()]
