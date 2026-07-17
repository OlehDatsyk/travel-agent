"""Hotel Recommendation Tool.

Real hotel-availability APIs (Amadeus, Booking.com, Expedia Rapid, etc.) all
require paid/partner credentials and OAuth flows that are impractical for a
default, zero-signup demo project. This tool therefore implements a
deterministic, clearly-labeled recommendation engine that produces
realistic, varied results seeded by destination + budget, behind the exact
same ``Tool`` interface a real provider would use.

To integrate a real provider: implement the HTTP call inside ``execute``
(or a helper it calls) and keep the same input/output contract - no other
part of the application needs to change.
"""

from __future__ import annotations

from typing import Any

from app.domain.exceptions import ToolExecutionError
from app.domain.ports import Tool
from app.infrastructure.tools.geocoding import geocode_place

_STYLES = [
    ("Budget", 1, 60, 110),
    ("Mid-Range", 2, 110, 220),
    ("Boutique", 3, 180, 320),
    ("Luxury", 4, 320, 650),
]

_AMENITY_POOL = [
    "Free Wi-Fi",
    "Breakfast included",
    "Rooftop bar",
    "Fitness center",
    "Airport shuttle",
    "Pool",
    "Pet friendly",
    "24-hour front desk",
    "Business center",
    "Spa",
]


def _budget_tier(budget_per_night: float | None) -> list[tuple[str, int, int, int]]:
    if budget_per_night is None:
        return _STYLES
    return [s for s in _STYLES if s[2] <= budget_per_night * 1.15] or [_STYLES[0]]


class HotelRecommendationTool(Tool):
    """Suggests hotels for a destination within an optional nightly budget."""

    name = "recommend_hotels"
    description = (
        "Suggest hotels for a destination, optionally filtered by a maximum nightly budget "
        "and minimum star rating. Use this for trip planning and budget optimization. "
        "Results are illustrative demo data, not live availability."
    )

    @property
    def parameters_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "location": {"type": "string", "description": "Destination city or area."},
                "max_budget_per_night": {
                    "type": "number",
                    "description": "Maximum budget per night in USD (optional).",
                    "minimum": 0,
                },
                "min_star_rating": {
                    "type": "integer",
                    "description": "Minimum star rating 1-5 (optional).",
                    "minimum": 1,
                    "maximum": 5,
                },
                "limit": {"type": "integer", "minimum": 1, "maximum": 10, "default": 5},
            },
            "required": ["location"],
            "additionalProperties": False,
        }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        location_query: str = kwargs["location"]
        max_budget = kwargs.get("max_budget_per_night")
        min_stars = kwargs.get("min_star_rating")
        limit = int(kwargs.get("limit") or 5)

        if not location_query:
            raise ToolExecutionError(self.name, "Missing required argument 'location'.")

        location = await geocode_place(location_query)
        seed = sum(ord(c) for c in location.name)
        tiers = _budget_tier(max_budget)
        if min_stars:
            tiers = [t for t in tiers if t[1] >= min_stars] or tiers

        hotels: list[dict[str, Any]] = []
        for i in range(limit):
            style_name, stars, low, high = tiers[i % len(tiers)]
            price = low + (seed + i * 37) % max(1, (high - low))
            amenities = [
                _AMENITY_POOL[(seed + i + j) % len(_AMENITY_POOL)] for j in range(3)
            ]
            rating = round(3.5 + ((seed + i * 11) % 15) / 10, 1)
            hotels.append(
                {
                    "name": f"{style_name} {location.name} Hotel #{i + 1}",
                    "style": style_name,
                    "star_rating": stars,
                    "guest_rating": min(rating, 5.0),
                    "price_per_night_usd": price,
                    "amenities": amenities,
                }
            )

        return {
            "location": {"name": location.name, "country": location.country},
            "hotels": hotels,
            "currency": "USD",
            "note": "Demo/illustrative data - integrate a live provider (e.g. Amadeus) for real availability.",
        }
