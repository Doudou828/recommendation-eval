"""Coupon codes accepted on the checkout preview."""
from __future__ import annotations

import money

# code -> (kind, value): percent = whole-percent off, amount = cents off
_COUPONS: dict[str, tuple[str, int]] = {
    "HALF50": ("percent", 50),
    "SAVE15": ("percent", 15),
    "VIP8": ("percent", 8),
    "MINUS20": ("amount", 2000),
}


class UnknownCoupon(KeyError):
    pass


def apply(code: str, total_cents: int) -> int:
    """Payable amount in cents after applying `code` to an order total."""
    try:
        kind, value = _COUPONS[code.strip().upper()]
    except KeyError:
        raise UnknownCoupon(code) from None
    if kind == "amount":
        return max(0, total_cents - value)
    return money.round_half_even(money.percent_of(total_cents, 100 - value))
