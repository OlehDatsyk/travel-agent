"""Maps Tool.

Provides location intelligence for the agent: geocoding, distance
calculation between two places, nearby landmark/attraction lookup (via the
free Wikipedia GeoSearch API), and restaurant suggestions.

Restaurant data has no reliable free/keyless global API, so it is served by
a deterministic, clearly-labeled suggestion engine. Swap in a real provider
(e.g. Google Places, Yelp Fusion) by replacing ``_suggest_restaurants`` with
an HTTP call, without changing the tool's public interface.
"""

from __future__ import annotations

import math
from typing import Any

from app.domain.exceptions import ToolExecutionError
from app.domain.ports import Tool
from app.infrastructure.http_client import get_http_client
from app.infrastructure.tools.geocoding import GeoLocation, geocode_place
from app.logging_config import get_logger

logger = get_logger(__name__)

_WIKIPEDIA_GEOSEARCH_URL = "https://en.wikipedia.org/w/api.php"

_CUISINES = [
    "Local & Traditional",
    "Modern / Fusion",
    "Seafood",
    "Vegetarian & Vegan",
    "Street Food",
    "Fine Dining",
    "Cafe & Bakery",
]
_PRICE_BANDS = ["$", "$$", "$$$", "$$$$"]


def _haversine_km(a: GeoLocation, b: GeoLocation) -> float:
    """Great-circle distance between two coordinates, in kilometers."""
    radius_km = 6371.0
    lat1, lon1, lat2, lon2 = map(math.radians, (a.latitude, a.longitude, b.latitude, b.longitude))
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * radius_km * math.asin(math.sqrt(h))


async def _nearby_landmarks(location: GeoLocation, limit: int = 8) -> list[dict[str, Any]]:
    client = get_http_client()
    try:
        response = await client.get(
            _WIKIPEDIA_GEOSEARCH_URL,
            params={
                "action": "query",
                "list": "geosearch",
                "gscoord": f"{location.latitude}|{location.longitude}",
                "gsradius": 10000,
                "gslimit": limit,
                "format": "json",
            },
        )
        response.raise_for_status()
        payload = response.json()
    except Exception as exc:  # noqa: BLE001
        logger.warning("Wikipedia geosearch failed: %s", exc)
        raise ToolExecutionError("get_maps_info", f"Could not fetch nearby attractions: {exc}") from exc

    results = payload.get("query", {}).get("geosearch", [])
    return [
        {
            "name": item["title"],
            "distance_meters": round(item.get("dist", 0)),
            "latitude": item.get("lat"),
            "longitude": item.get("lon"),
        }
        for item in results
    ]


def _suggest_restaurants(location: GeoLocation, limit: int = 6) -> list[dict[str, Any]]:
    """Deterministic demo restaurant suggestions, seeded by location name.

    NOTE: This is placeholder/demo data (clearly labeled in the response),
    intended to be swapped for a real Places/Yelp API in production.
    """
    seed = sum(ord(c) for c in location.name)
    suggestions = []
    for i in range(limit):
        cuisine = _CUISINES[(seed + i) % len(_CUISINES)]
        price = _PRICE_BANDS[(seed + i * 3) % len(_PRICE_BANDS)]
        rating = round(3.6 + ((seed + i * 7) % 14) / 10, 1)
        suggestions.append(
            {
                "name": f"{cuisine.split(' ')[0]} House of {location.name} #{i + 1}",
                "cuisine": cuisine,
                "price_band": price,
                "approx_rating": min(rating, 5.0),
                "note": "Demo suggestion - integrate a Places/Yelp API for real listings.",
            }
        )
    return suggestions


class MapsTool(Tool):
    """Resolves locations, distances, nearby attractions, and restaurants."""

    name = "get_maps_info"
    description = (
        "Get location intelligence: geocode a place, compute distance between two places, "
        "list nearby tourist attractions/landmarks, or suggest restaurants for a destination. "
        "Use this for destination comparison, local attractions, and restaurant suggestions."
    )

    @property
    def parameters_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["geocode", "distance", "attractions", "restaurants"],
                    "description": "Which map operation to perform.",
                },
                "location": {
                    "type": "string",
                    "description": "Primary place name. Required for geocode, attractions, restaurants.",
                },
                "destination_location": {
                    "type": "string",
                    "description": "Second place name, required only when action='distance'.",
                },
                "limit": {
                    "type": "integer",
                    "description": "Max number of results for attractions/restaurants.",
                    "minimum": 1,
                    "maximum": 15,
                    "default": 6,
                },
            },
            "required": ["action"],
            "additionalProperties": False,
        }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        action: str = kwargs["action"]
        limit: int = int(kwargs.get("limit") or 6)

        if action == "geocode":
            location = await geocode_place(self._require(kwargs, "location"))
            return {"location": self._loc_dict(location)}

        if action == "distance":
            origin = await geocode_place(self._require(kwargs, "location"))
            destination = await geocode_place(self._require(kwargs, "destination_location"))
            distance_km = round(_haversine_km(origin, destination), 1)
            return {
                "origin": self._loc_dict(origin),
                "destination": self._loc_dict(destination),
                "distance_km": distance_km,
                "distance_miles": round(distance_km * 0.621371, 1),
                "note": "Straight-line (great-circle) distance, not driving/flight route distance.",
            }

        if action == "attractions":
            location = await geocode_place(self._require(kwargs, "location"))
            landmarks = await _nearby_landmarks(location, limit=limit)
            return {"location": self._loc_dict(location), "attractions": landmarks, "source": "wikipedia.org"}

        if action == "restaurants":
            location = await geocode_place(self._require(kwargs, "location"))
            restaurants = _suggest_restaurants(location, limit=limit)
            return {"location": self._loc_dict(location), "restaurants": restaurants}

        raise ToolExecutionError(self.name, f"Unsupported action '{action}'.")

    @staticmethod
    def _require(kwargs: dict[str, Any], key: str) -> str:
        value = kwargs.get(key)
        if not value:
            raise ToolExecutionError("get_maps_info", f"Missing required argument '{key}'.")
        return str(value)

    @staticmethod
    def _loc_dict(location: GeoLocation) -> dict[str, Any]:
        return {
            "name": location.name,
            "country": location.country,
            "region": location.admin1,
            "latitude": location.latitude,
            "longitude": location.longitude,
        }
