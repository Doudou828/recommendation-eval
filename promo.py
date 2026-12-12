"""Flash sales: time-boxed extra discounts on selected products.

Sale windows are entered by the ops team in the merchandising console and
copied here as `YYYY-MM-DD HH:MM` strings.
"""
from __future__ import annotations

from datetime import datetime, timezone

_FMT = "%Y-%m-%d %H:%M"

# (product_id, start, end, discount_pct)
_FLASH_SALES: list[tuple[str, str, str, int]] = [
    ("PRODUCT-5", "2026-12-24 20:00", "2026-12-24 22:00", 30),
    ("PRODUCT-8", "2026-12-25 10:00", "2026-12-25 12:00", 20),
    ("PRODUCT-3", "2026-12-31 23:00", "2027-01-01 01:00", 40),
]


def _parse(ts: str) -> datetime:
    return datetime.strptime(ts, _FMT).replace(tzinfo=timezone.utc)


def active_discount(product_id: str, now: datetime | None = None) -> int:
    """Flash-sale discount (whole percent) for `product_id` at `now`; 0 if none."""
    now = now or datetime.now(timezone.utc)
    for pid, start, end, pct in _FLASH_SALES:
        if pid == product_id and _parse(start) <= now < _parse(end):
            return pct
    return 0
