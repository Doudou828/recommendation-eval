"""Tests for personalize.py."""
from __future__ import annotations

import personalize


def test_related_products_move_to_front():
    personalize.record_views("sess-a", ["PRODUCT-0"])
    out = personalize.rerank("sess-a", ["PRODUCT-1", "PRODUCT-2", "PRODUCT-3"])
    assert out[0] == "PRODUCT-2"
    assert sorted(out) == ["PRODUCT-1", "PRODUCT-2", "PRODUCT-3"]


def test_history_is_capped():
    personalize.record_views("sess-b", [f"SKU-{i}" for i in range(100)])
    assert len(personalize.recently_viewed("sess-b")) <= 20
