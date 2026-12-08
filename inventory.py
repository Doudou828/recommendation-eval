"""Stock levels for recommendable products.

The warehouse sync job rewrites `_WAREHOUSE_FEED` below from the WMS export
(one `sku,qty` line per product). Products with no stock left are hidden from
recommendations so shoppers aren't sent to a sold-out product page.
"""
from __future__ import annotations

# --- synced from WMS export, do not edit by hand ---------------------------
_WAREHOUSE_FEED = """\
# sku,qty
product-0,12
product-1,0
product-2,7
product-3,0
product-4,25
product-5,4
product-6,0
product-7,3
product-8,9
product-9,16
"""
# ---------------------------------------------------------------------------


def parse_feed(text: str) -> dict[str, int]:
    stock: dict[str, int] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        sku, qty = line.split(",")
        stock[sku.strip()] = int(qty)
    return stock


_STOCK = parse_feed(_WAREHOUSE_FEED)


def in_stock(product_id: str, stock: dict[str, int] | None = None) -> bool:
    """True unless the product is known to have zero units left.

    Products missing from the feed (e.g. newly listed, not yet synced) are
    treated as available.
    """
    levels = _STOCK if stock is None else stock
    return levels.get(product_id, 1) > 0
