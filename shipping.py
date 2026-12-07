"""Shipping fee estimate shown on the product card."""
from __future__ import annotations

import math

# region -> (base fee for first 1kg, fee per additional started 500g), cents
_RATES: dict[str, tuple[int, int]] = {
    "CN-NORTH": (800, 200),
    "CN-EAST": (600, 150),
    "CN-SOUTH": (700, 200),
    "HK": (2500, 800),
}

FREE_SHIPPING_THRESHOLD_CENTS = 9900  # orders of ¥99 or more ship free (mainland only)


def fee_cents(region: str, weight_g: int, order_total_cents: int = 0) -> int:
    if weight_g <= 0:
        raise ValueError("weight must be positive")
    base, step = _RATES.get(region, _RATES["CN-NORTH"])
    if region != "HK" and order_total_cents >= FREE_SHIPPING_THRESHOLD_CENTS:
        return 0
    extra = max(0, weight_g - 1000)
    return base + step * math.ceil(extra / 500)
