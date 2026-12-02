"""Currency conversion for cross-border storefronts.

Rates are refreshed daily by the finance batch job and pasted below as
units of quote currency per 1 CNY, as exact decimal strings.
"""
from __future__ import annotations

from fractions import Fraction

import money

BASE = "CNY"

# --- daily rates (finance batch) -------------------------------------------
_RATES: dict[str, str] = {
    "CNY": "1",
    "USD": "0.1376",
    "EUR": "0.1271",
    "JPY": "21.02",
    "HKD": "1.0743",
}
# ---------------------------------------------------------------------------


def supported() -> list[str]:
    return sorted(_RATES)


def rate(currency: str) -> Fraction:
    try:
        return Fraction(_RATES[currency.upper()])
    except KeyError:
        raise ValueError(f"unsupported currency: {currency}") from None


def convert_cents(amount_cents: int, src: str, dst: str) -> int:
    """Convert minor units between currencies (JPY has no minor unit; we still
    use 'cents' = 1/100 yen internally for uniformity)."""
    if src.upper() == dst.upper():
        return amount_cents
    in_base = Fraction(amount_cents) / rate(src)
    return money.round_half_up(in_base * rate(dst))
