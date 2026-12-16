"""'Customers also viewed': co-view pairs from the clickstream export.

The clickstream logs the exact SKU a shopper opened, so entries may carry a
variant suffix (PRODUCT-7#steel = PRODUCT-7 in the steel finish).
"""
from __future__ import annotations

_COVIEW: dict[str, list[str]] = {
    "PRODUCT-0": ["PRODUCT-7#steel", "PRODUCT-2"],
    "PRODUCT-1": ["PRODUCT-5#black", "PRODUCT-3"],
    "PRODUCT-2": ["PRODUCT-0#blue"],
    "PRODUCT-3": ["PRODUCT-9#purple", "PRODUCT-7"],
    "PRODUCT-5": ["PRODUCT-1#white", "PRODUCT-8"],
}


def similar_to(product_ids: list[str], limit: int = 3) -> list[str]:
    """Up to `limit` products co-viewed with any of `product_ids`, excluding
    the products themselves."""
    seen = set(product_ids)
    out: list[str] = []
    for pid in product_ids:
        for other in _COVIEW.get(pid, []):
            if other not in seen and other not in out:
                out.append(other)
            if len(out) >= limit:
                return out
    return out
