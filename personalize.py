"""Session-based personalization ("because you viewed ...").

Remembers the last few products a shopper viewed in this session and moves
related products to the front of their recommendations.
"""
from __future__ import annotations

# products that are frequently viewed together (from the weekly co-view job)
_RELATED: dict[str, list[str]] = {
    "PRODUCT-0": ["PRODUCT-2"],
    "PRODUCT-1": ["PRODUCT-3", "PRODUCT-2"],
    "PRODUCT-2": ["PRODUCT-0"],
    "PRODUCT-3": ["PRODUCT-1"],
    "PRODUCT-5": ["PRODUCT-7"],
    "PRODUCT-7": ["PRODUCT-5", "PRODUCT-3"],
}

_HISTORY_LEN = 20

# session id -> recently viewed product ids (most recent last)
_viewed: dict[str, list[str]] = {}


def record_views(session_id: str | None, product_ids: list[str]) -> None:
    history = _viewed.setdefault(session_id or "", [])
    history.extend(product_ids)
    del history[:-_HISTORY_LEN]


def recently_viewed(session_id: str | None) -> list[str]:
    return list(_viewed.get(session_id or "", []))


def rerank(session_id: str | None, candidates: list[str]) -> list[str]:
    """Move products related to this session's recent views to the front,
    keeping the incoming order otherwise."""
    boosted: list[str] = []
    for viewed in reversed(recently_viewed(session_id)):
        for rel in _RELATED.get(viewed, []):
            if rel in candidates and rel not in boosted:
                boosted.append(rel)
    return boosted + [p for p in candidates if p not in boosted]
