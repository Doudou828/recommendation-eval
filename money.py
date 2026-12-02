"""Money helpers. All amounts are integer cents; never store money as float."""
from __future__ import annotations

from fractions import Fraction


def round_half_up(value: Fraction | int) -> int:
    """Round a non-negative exact amount of cents to the nearest cent, .5 going up."""
    value = Fraction(value)
    if value < 0:
        return -round_half_up(-value)
    return int(value + Fraction(1, 2))


def round_half_even(value: Fraction | int) -> int:
    """Banker's rounding: .5 goes to the nearest even cent."""
    return round(Fraction(value))


def percent_of(cents: int, pct: int | Fraction) -> Fraction:
    """Exact `pct` percent of `cents` (no rounding)."""
    return Fraction(cents) * Fraction(pct) / 100


def format_cents(cents: int, symbol: str = "¥") -> str:
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{symbol}{cents // 100}.{cents % 100:02d}"


def parse_price(text: str) -> int:
    """'19.99' / '¥19.99' / '19' -> cents."""
    text = text.strip().lstrip("¥$€").replace(",", "")
    if "." in text:
        whole, frac = text.split(".", 1)
        frac = (frac + "00")[:2]
    else:
        whole, frac = text, "00"
    return int(whole or "0") * 100 + int(frac)
