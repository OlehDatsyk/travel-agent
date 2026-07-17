"""Shared geocoding helper.

Uses the free, keyless Open-Meteo Geocoding API to resolve a place name
(city, landmark, region, etc.) to latitude/longitude coordinates. This is
shared by the weather and maps tools to avoid duplicating HTTP logic.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.domain.exceptions import ToolExecutionError
from app.infrastructure.http_client import get_http_client
from app.logging_config import get_logger

logger = get_logger(__name__)

_GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"


@dataclass(slots=True)
class GeoLocation:
    name: str
    country: str
    latitude: float
    longitude: float
    timezone: str | None = None
    admin1: str | None = None


async def geocode_place(query: str) -> GeoLocation:
    """Resolve a free-text place name to coordinates.

    Raises
    ------
    ToolExecutionError
        If the place cannot be resolved or the geocoding service fails.
    """
    client = get_http_client()
    try:
        response = await client.get(
            _GEOCODE_URL,
            params={"name": query, "count": 1, "language": "en", "format": "json"},
        )
        response.raise_for_status()
        payload = response.json()
    except Exception as exc:  # noqa: BLE001 - normalized into ToolExecutionError below
        logger.warning("Geocoding request failed for %r: %s", query, exc)
        raise ToolExecutionError("geocode", f"Could not reach geocoding service: {exc}") from exc

    results = payload.get("results") or []
    if not results:
        raise ToolExecutionError("geocode", f"No location found matching '{query}'.")

    top = results[0]
    return GeoLocation(
        name=top.get("name", query),
        country=top.get("country", "Unknown"),
        latitude=top["latitude"],
        longitude=top["longitude"],
        timezone=top.get("timezone"),
        admin1=top.get("admin1"),
    )
