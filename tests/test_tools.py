"""Unit tests for individual tool implementations.

All external HTTP/geocoding calls are mocked so the suite runs deterministically
and offline.
"""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from app.domain.exceptions import ToolExecutionError
from app.infrastructure.tools.currency_tool import CurrencyTool
from app.infrastructure.tools.flight_tool import FlightInformationTool
from app.infrastructure.tools.geocoding import GeoLocation
from app.infrastructure.tools.hotel_tool import HotelRecommendationTool
from app.infrastructure.tools.maps_tool import MapsTool, _haversine_km

LISBON = GeoLocation(name="Lisbon", country="Portugal", latitude=38.7167, longitude=-9.1333)
PORTO = GeoLocation(name="Porto", country="Portugal", latitude=41.1621, longitude=-8.6211)


class _FakeResponse:
    def __init__(self, payload: dict) -> None:
        self._payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        return self._payload


@pytest.mark.asyncio
async def test_currency_tool_converts_amount() -> None:
    fake_client = AsyncMock()
    fake_client.get = AsyncMock(
        return_value=_FakeResponse({"rates": {"EUR": 0.9}, "date": "2026-07-17"})
    )

    with patch(
        "app.infrastructure.tools.currency_tool.get_http_client", return_value=fake_client
    ):
        tool = CurrencyTool()
        result = await tool.execute(amount=100, from_currency="usd", to_currency="eur")

    assert result["converted_amount"] == 90.0
    assert result["from_currency"] == "USD"
    assert result["to_currency"] == "EUR"


@pytest.mark.asyncio
async def test_currency_tool_raises_on_unknown_currency() -> None:
    fake_client = AsyncMock()
    fake_client.get = AsyncMock(return_value=_FakeResponse({"rates": {}, "date": "2026-07-17"}))

    with patch(
        "app.infrastructure.tools.currency_tool.get_http_client", return_value=fake_client
    ):
        tool = CurrencyTool()
        with pytest.raises(ToolExecutionError):
            await tool.execute(amount=10, from_currency="USD", to_currency="ZZZ")


def test_haversine_distance_lisbon_porto() -> None:
    distance = _haversine_km(LISBON, PORTO)
    # Real-world distance is ~274km; allow generous tolerance for the test.
    assert 250 <= distance <= 300


@pytest.mark.asyncio
async def test_maps_tool_distance_action() -> None:
    async def fake_geocode(query: str) -> GeoLocation:
        return LISBON if "lisbon" in query.lower() else PORTO

    with patch("app.infrastructure.tools.maps_tool.geocode_place", side_effect=fake_geocode):
        tool = MapsTool()
        result = await tool.execute(action="distance", location="Lisbon", destination_location="Porto")

    assert result["origin"]["name"] == "Lisbon"
    assert result["destination"]["name"] == "Porto"
    assert result["distance_km"] > 0


@pytest.mark.asyncio
async def test_maps_tool_requires_action_specific_fields() -> None:
    tool = MapsTool()
    with pytest.raises(ToolExecutionError):
        await tool.execute(action="geocode")


@pytest.mark.asyncio
async def test_hotel_recommendation_tool_respects_limit() -> None:
    with patch("app.infrastructure.tools.hotel_tool.geocode_place", new=AsyncMock(return_value=LISBON)):
        tool = HotelRecommendationTool()
        result = await tool.execute(location="Lisbon", limit=3)

    assert len(result["hotels"]) == 3
    assert all("price_per_night_usd" in h for h in result["hotels"])


@pytest.mark.asyncio
async def test_flight_information_tool_rejects_past_dates() -> None:
    with patch("app.infrastructure.tools.flight_tool.geocode_place", new=AsyncMock(return_value=LISBON)):
        tool = FlightInformationTool()
        with pytest.raises(ToolExecutionError):
            await tool.execute(origin="New York", destination="Lisbon", departure_date="2000-01-01")


@pytest.mark.asyncio
async def test_flight_information_tool_returns_sorted_options() -> None:
    async def fake_geocode(query: str) -> GeoLocation:
        return LISBON if "lisbon" in query.lower() else PORTO

    with patch("app.infrastructure.tools.flight_tool.geocode_place", side_effect=fake_geocode):
        tool = FlightInformationTool()
        result = await tool.execute(origin="Porto", destination="Lisbon", departure_date="2027-01-01")

    prices = [opt["estimated_price_usd"] for opt in result["flight_options"]]
    assert prices == sorted(prices)
