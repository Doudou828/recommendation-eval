"""Tests for bundle.py."""
from __future__ import annotations

import bundle


def test_empty_bundle_is_free():
    assert bundle.bundle_price_cents([], 10) == 0


def test_no_discount_is_sum_of_list_prices():
    assert bundle.bundle_price_cents(["PRODUCT-0", "PRODUCT-2"], 0) == 1999 + 999
