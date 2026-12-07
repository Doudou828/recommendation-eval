"""Keyword search over product titles, brands and tags."""
from __future__ import annotations

import re

import catalog_meta

_TOKEN = re.compile(r"[a-z0-9]+")


def tokens(text: str) -> list[str]:
    return _TOKEN.findall(text.lower())


def _score(product: catalog_meta.Product, query_tokens: list[str]) -> float:
    title = tokens(product.title)
    score = 0.0
    for q in query_tokens:
        if q in title:
            score += 2.0
        elif any(t.startswith(q) for t in title):
            score += 1.0
        if q == product.brand.lower():
            score += 1.5
        if q in product.tags:
            score += 1.0
    return score


def search(query: str, page: int = 1, page_size: int = 10) -> dict:
    """Ranked search results; `page` is 1-based. Ties break by product id so
    paging is stable across requests."""
    if page < 1 or page_size < 1:
        raise ValueError("page and page_size must be >= 1")
    q = tokens(query)
    hits = [(p.id, _score(p, q)) for p in catalog_meta.all_products()]
    hits = [(pid, s) for pid, s in hits if s > 0]
    hits.sort(key=lambda h: (-h[1], h[0]))
    start = (page - 1) * page_size
    return {
        "query": query,
        "total": len(hits),
        "results": [pid for pid, _ in hits[start:start + page_size]],
    }
