"""Rating aggregation for product cards.

Uses a Bayesian average so a product with two 5-star reviews doesn't outrank
one with five hundred 4.8-star reviews.
"""
from __future__ import annotations

from collections import defaultdict

PRIOR_MEAN = 3.8
PRIOR_WEIGHT = 20

_ratings: dict[str, list[int]] = defaultdict(list)


def add_rating(product_id: str, stars: int) -> None:
    if not 1 <= stars <= 5:
        raise ValueError("stars must be 1..5")
    _ratings[product_id].append(stars)


def summary(product_id: str) -> dict:
    rs = _ratings.get(product_id, [])
    n = len(rs)
    raw = sum(rs) / n if n else None
    bayes = (PRIOR_MEAN * PRIOR_WEIGHT + sum(rs)) / (PRIOR_WEIGHT + n)
    return {"count": n, "average": None if raw is None else round(raw, 2), "score": round(bayes, 3)}


def histogram(product_id: str) -> dict[int, int]:
    h = {s: 0 for s in range(1, 6)}
    for s in _ratings.get(product_id, []):
        h[s] += 1
    return h
