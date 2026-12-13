"""Bundle pricing for "frequently bought together" sets."""
from __future__ import annotations

import pricing


def bundle_price_cents(product_ids: list[str], discount_pct: int) -> int:
    """Price of buying all of `product_ids` together with a member discount."""
    return sum(pricing.member_price_cents(pid, discount_pct) for pid in product_ids)
