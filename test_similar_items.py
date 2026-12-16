"""Tests for similar_items.py."""
from __future__ import annotations

import similar_items


def test_excludes_inputs_and_respects_limit():
    out = similar_items.similar_to(["PRODUCT-0", "PRODUCT-2"], limit=5)
    assert "PRODUCT-0" not in out and "PRODUCT-2" not in out
    assert len(similar_items.similar_to(["PRODUCT-0", "PRODUCT-1", "PRODUCT-3"], limit=2)) == 2


def test_unknown_product_has_no_neighbours():
    assert similar_items.similar_to(["PRODUCT-NEW"]) == []
