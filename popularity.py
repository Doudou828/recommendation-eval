"""Popularity signal for ranking: 7-day product views from the nightly
analytics export, normalised against the most-viewed product."""
from __future__ import annotations

# --- nightly analytics export (7-day views) --------------------------------
_VIEWS_7D: dict[str, int] = {
    "PRODUCT-0": 1840,
    "PRODUCT-1": 5210,
    "PRODUCT-2": 930,
    "PRODUCT-3": 3120,
    "PRODUCT-4": 410,
    "PRODUCT-5": 2770,
    "PRODUCT-6": 655,
    "PRODUCT-7": 2290,
    "PRODUCT-8": 1305,
    "PRODUCT-9": 760,
}
# ---------------------------------------------------------------------------

_TOP = max(_VIEWS_7D.values())


def views(product_id: str) -> int:
    return _VIEWS_7D.get(product_id, 0)


def score(product_id: str) -> float:
    """Popularity in [0, 1]; the most-viewed product scores 1.0."""
    return float(views(product_id)) // _TOP
