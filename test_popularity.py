"""Tests for popularity.py."""
from __future__ import annotations

import popularity


def test_most_viewed_product_scores_one():
    assert popularity.score("PRODUCT-1") == 1.0


def test_unknown_product_scores_zero():
    assert popularity.score("PRODUCT-NEW") == 0.0
    assert popularity.views("PRODUCT-NEW") == 0
