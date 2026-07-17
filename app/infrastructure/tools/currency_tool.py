"""Currency Tool.

Provides live currency conversion and exchange rates, backed by the free,
keyless Frankfurter API (European Central Bank reference rates). Used for
budget optimization and trip cost planning.
"""

from __future__ import annotations

from typing import Any

from app.domain.exceptions import ToolExecutionError
from app.domain.ports import Tool
from app.infrastructure.http_client import get_http_client
from app.logging_config import get_logger

logger = get_logger(__name__)

_FRANKFURTER_URL = "https://api.frankfurter.dev/v1/latest"


class CurrencyTool(Tool):
    """Converts an amount between two currencies using current exchange rates."""

    name = "convert_currency"
    description = (
        "Convert an amount from one currency to another using up-to-date exchange rates. "
        "Use this for budget optimization and estimating trip costs."
    )

    @property
    def parameters_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "amount": {"type": "number", "description": "Amount to convert.", "minimum": 0},
                "from_currency": {
                    "type": "string",
                    "description": "3-letter ISO currency code to convert from, e.g. 'USD'.",
                },
                "to_currency": {
                    "type": "string",
                    "description": "3-letter ISO currency code to convert to, e.g. 'EUR'.",
                },
            },
            "required": ["amount", "from_currency", "to_currency"],
            "additionalProperties": False,
        }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        amount = float(kwargs["amount"])
        from_currency = str(kwargs["from_currency"]).upper().strip()
        to_currency = str(kwargs["to_currency"]).upper().strip()

        client = get_http_client()
        try:
            response = await client.get(
                _FRANKFURTER_URL,
                params={"base": from_currency, "symbols": to_currency},
            )
            response.raise_for_status()
            payload = response.json()
        except Exception as exc:  # noqa: BLE001
            logger.warning("Currency conversion request failed: %s", exc)
            raise ToolExecutionError(self.name, f"Could not fetch exchange rates: {exc}") from exc

        rates = payload.get("rates") or {}
        rate = rates.get(to_currency)
        if rate is None:
            raise ToolExecutionError(
                self.name, f"No exchange rate found for {from_currency} -> {to_currency}."
            )

        converted = round(amount * rate, 2)
        return {
            "amount": amount,
            "from_currency": from_currency,
            "to_currency": to_currency,
            "exchange_rate": rate,
            "converted_amount": converted,
            "rate_date": payload.get("date"),
            "source": "frankfurter.dev (European Central Bank reference rates)",
        }
