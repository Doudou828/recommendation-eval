"""Weekly 'picked for you' e-mail digest (rendered as plain text)."""
from __future__ import annotations

import catalog_meta
import money
import pricing

MAX_ITEMS = 5


def render(user_name: str, product_ids: list[str], discount_pct: int = 0) -> str:
    lines = [f"Hi {user_name}, here are this week's picks for you:", ""]
    shown = 0
    for pid in product_ids:
        meta = catalog_meta.get(pid)
        if meta is None:
            continue
        price = pricing.list_price_cents(pid)
        line = f"- {meta.title} ({meta.brand}) {money.format_cents(price)}"
        if discount_pct:
            line += f"  member {money.format_cents(pricing.member_price_cents(pid, discount_pct))}"
        lines.append(line)
        shown += 1
        if shown >= MAX_ITEMS:
            break
    if shown == 0:
        lines.append("- (nothing new this week)")
    lines += ["", "Unsubscribe: https://shop.example.com/prefs"]
    return "\n".join(lines)
