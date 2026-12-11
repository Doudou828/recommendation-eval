"""Tests for blocklist.py and the trending endpoint's use of it."""
from __future__ import annotations

import blocklist
import cache
import recommendation_server as rs


def test_hidden_products_are_tracked_per_user():
    blocklist.hide("u-1", "PRODUCT-7")
    assert "PRODUCT-7" in blocklist.hidden_for("u-1")
    assert blocklist.hidden_for("u-2") == set()
    assert blocklist.hidden_for(None) == set()


def test_trending_respects_hidden_products(monkeypatch):
    monkeypatch.setattr(rs, "_trending_cache", cache.TTLCache())
    blocklist.hide("u-3", "PRODUCT-0")
    assert "PRODUCT-0" not in rs.trending_for("u-3")
