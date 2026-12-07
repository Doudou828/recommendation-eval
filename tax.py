"""Tax amount shown on the checkout preview.

Tax is computed on the order total and, per the tax bureau's e-invoice rule,
rounded half-to-even (banker's rounding) — unlike every other price we show,
which is rounded half-up.
"""
from __future__ import annotations

import money

# region -> tax rate in percent
_RATES: dict[str, int] = {"CN-NORTH": 13, "CN-EAST": 13, "CN-SOUTH": 13, "HK": 0}


def rate_pct(region: str) -> int:
    return _RATES.get(region, 13)


def tax_cents(total_cents: int, region: str) -> int:
    return money.round_half_even(money.percent_of(total_cents, rate_pct(region)))
