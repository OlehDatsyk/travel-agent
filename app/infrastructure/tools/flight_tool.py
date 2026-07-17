"""Flight Information Tool.

Like the hotel tool, live flight-search APIs (Amadeus Self-Service, Skyscanner,
Duffel, etc.) require paid credentials and complex OAuth/partner onboarding.
This tool implements a deterministic, clearly-labeled flight-option generator
behind the same ``Tool`` interface, so a real provider can be dropped in
later without touching the agent or API layers.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from app.domain.exceptions import ToolExecutionError
from app.domain.ports import Tool
from app.infrastructure.tools.geocoding import geocode_place

_AIRLINES = [
    "AeroLink",
    "SkyBridge Air",
    "Northwind Airways",
    "BlueHorizon",
    "Continental Wing",
    "Meridian Air",
]
_CABIN_MULTIPLIER = {"economy": 1.0, "premium_economy": 1.6, "business": 3.2, "first": 5.0}


def _estimate_base_price(distance_km: float) -> float:
    # Simple illustrative pricing model: base fare + per-km rate.
    return 60.0 + distance_km * 0.09


class FlightInformationTool(Tool):
    """Provides illustrative flight options and rough fare estimates."""

    name = "get_flight_information"
    description = (
        "Get illustrative flight options and fare estimates between two locations for a given "
        "departure date. Use this for trip planning and budget optimization. "
        "Results are demo estimates, not live bookable fares."
    )

    @property
    def parameters_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "origin": {"type": "string", "description": "Departure city or airport area."},
                "destination": {"type": "string", "description": "Arrival city or airport area."},
                "departure_date": {
                    "type": "string",
                    "description": "Departure date in YYYY-MM-DD format.",
                },
                "cabin_class": {
                    "type": "string",
                    "enum": ["economy", "premium_economy", "business", "first"],
                    "default": "economy",
                },
            },
            "required": ["origin", "destination", "departure_date"],
            "additionalProperties": False,
        }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        origin_query: str = kwargs["origin"]
        destination_query: str = kwargs["destination"]
        departure_date_str: str = kwargs["departure_date"]
        cabin_class: str = kwargs.get("cabin_class") or "economy"

        try:
            departure_date = datetime.strptime(departure_date_str, "%Y-%m-%d").date()
        except ValueError as exc:
            raise ToolExecutionError(
                self.name, f"Invalid departure_date '{departure_date_str}', expected YYYY-MM-DD."
            ) from exc

        if departure_date < date.today():
            raise ToolExecutionError(self.name, "departure_date cannot be in the past.")

        origin = await geocode_place(origin_query)
        destination = await geocode_place(destination_query)

        from app.infrastructure.tools.maps_tool import _haversine_km  # local import avoids cycle

        distance_km = _haversine_km(origin, destination)
        base_price = _estimate_base_price(distance_km)
        multiplier = _CABIN_MULTIPLIER.get(cabin_class, 1.0)

        seed = int(distance_km) + sum(ord(c) for c in origin.name + destination.name)
        options: list[dict[str, Any]] = []
        for i in range(4):
            airline = _AIRLINES[(seed + i) % len(_AIRLINES)]
            duration_hours = round(max(1.0, distance_km / 780) + (i * 0.4), 1)
            stops = 0 if i == 0 else (1 if i < 3 else 2)
            price = round(base_price * multiplier * (1 + i * 0.18), 2)
            departure_time = f"{(6 + i * 4) % 24:02d}:{(seed * (i + 1)) % 60:02d}"
            options.append(
                {
                    "airline": airline,
                    "stops": stops,
                    "duration_hours": duration_hours,
                    "estimated_price_usd": price,
                    "departure_time_local": departure_time,
                    "cabin_class": cabin_class,
                }
            )

        options.sort(key=lambda o: o["estimated_price_usd"])

        return {
            "origin": {"name": origin.name, "country": origin.country},
            "destination": {"name": destination.name, "country": destination.country},
            "departure_date": departure_date_str,
            "approx_distance_km": round(distance_km, 1),
            "flight_options": options,
            "currency": "USD",
            "note": "Demo/illustrative fare estimates - integrate a live provider (e.g. Amadeus/Duffel) for real bookable fares.",
        }
