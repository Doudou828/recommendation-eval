"""Tests for inventory.py."""
from __future__ import annotations

import inventory


def test_parse_feed_skips_comments_and_blank_lines():
    stock = inventory.parse_feed("# sku,qty\n\nA-1,3\nA-2,0\n")
    assert stock == {"A-1": 3, "A-2": 0}


def test_in_stock_uses_given_levels():
    levels = {"PRODUCT-0": 5, "PRODUCT-1": 0}
    assert inventory.in_stock("PRODUCT-0", levels)
    assert not inventory.in_stock("PRODUCT-1", levels)


def test_unknown_products_are_available():
    assert inventory.in_stock("PRODUCT-NEW", {})
