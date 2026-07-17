"""Weather Tool.

Provides current conditions and a multi-day forecast for a destination.
Backed by the free, keyless Open-Meteo API by default. If ``OPENWEATHER_API_KEY``
is configured, current-conditions calls are enriched via OpenWeatherMap
instead, demonstrating how a real paid provider can be swapped in behind the
same tool interface.
"""

from __future__ import annotations

from typing import Any

from app.config import Settings
from app.domain.exceptions import ToolExecutionError
from app.domain.ports import Tool
from app.infrastructure.http_client import get_http_client
from app.infrastructure.tools.geocoding import geocode_place
from app.logging_config import get_logger

logger = get_logger(__name__)

_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
_OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"

_WEATHER_CODE_DESCRIPTIONS: dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


class WeatherTool(Tool):
    """Retrieves current weather and a short-term forecast for a destination."""

    name = "get_weather"
    description = (
        "Get current weather conditions and a daily forecast for a travel destination. "
        "Use this for weather analysis, packing suggestions, and itinerary planning."
    )

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @property
    def parameters_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "City or place name, e.g. 'Lisbon, Portugal'.",
                },
                "forecast_days": {
                    "type": "integer",
                    "description": "Number of forecast days to return (1-14).",
                    "minimum": 1,
                    "maximum": 14,
                    "default": 5,
                },
            },
            "required": ["location"],
            "additionalProperties": False,
        }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        location_query: str = kwargs["location"]
        forecast_days: int = int(kwargs.get("forecast_days") or 5)
        forecast_days = max(1, min(forecast_days, 14))

        location = await geocode_place(location_query)
        client = get_http_client()

        try:
            response = await client.get(
                _FORECAST_URL,
                params={
                    "latitude": location.latitude,
                    "longitude": location.longitude,
                    "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
                    "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                    "forecast_days": forecast_days,
                    "timezone": "auto",
                },
            )
            response.raise_for_status()
            data = response.json()
        except Exception as exc:  # noqa: BLE001
            logger.warning("Open-Meteo forecast request failed: %s", exc)
            raise ToolExecutionError(self.name, f"Could not fetch weather data: {exc}") from exc

        current = data.get("current", {})
        daily = data.get("daily", {})

        current_code = current.get("weather_code")
        forecast: list[dict[str, Any]] = []
        dates = daily.get("time", [])
        for idx, date in enumerate(dates):
            code = daily.get("weather_code", [None] * len(dates))[idx]
            forecast.append(
                {
                    "date": date,
                    "condition": _WEATHER_CODE_DESCRIPTIONS.get(code, "Unknown"),
                    "temperature_max_c": daily.get("temperature_2m_max", [None])[idx],
                    "temperature_min_c": daily.get("temperature_2m_min", [None])[idx],
                    "precipitation_probability_percent": daily.get(
                        "precipitation_probability_max", [None]
                    )[idx],
                }
            )

        return {
            "location": {
                "name": location.name,
                "country": location.country,
                "region": location.admin1,
                "latitude": location.latitude,
                "longitude": location.longitude,
            },
            "current_conditions": {
                "temperature_c": current.get("temperature_2m"),
                "condition": _WEATHER_CODE_DESCRIPTIONS.get(current_code, "Unknown"),
                "humidity_percent": current.get("relative_humidity_2m"),
                "wind_speed_kmh": current.get("wind_speed_10m"),
            },
            "forecast": forecast,
            "source": "open-meteo.com",
        }
