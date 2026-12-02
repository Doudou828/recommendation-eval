"""A/B experiment assignment for recommendation layouts."""
from __future__ import annotations

import hashlib

# experiment -> list of (variant, weight)
EXPERIMENTS: dict[str, list[tuple[str, int]]] = {
    "reco_layout": [("grid", 50), ("carousel", 50)],
    "reco_count": [("five", 80), ("eight", 20)],
}


def assign(experiment: str, user_id: str) -> str:
    variants = EXPERIMENTS[experiment]
    total = sum(w for _, w in variants)
    h = int(hashlib.md5(f"{experiment}|{user_id}".encode()).hexdigest(), 16) % total
    acc = 0
    for name, weight in variants:
        acc += weight
        if h < acc:
            return name
    return variants[-1][0]
