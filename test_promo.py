"""Tests for promo.py."""
from __future__ import annotations

from datetime import datetime, timezone

import promo


def test_no_discount_for_products_without_a_sale():
    assert promo.active_discount("PRODUCT-0", datetime(2026, 12, 24, 14, 0, tzinfo=timezone.utc)) == 0


def test_no_discount_long_after_the_sale():
    assert promo.active_discount("PRODUCT-5", datetime(2027, 3, 1, tzinfo=timezone.utc)) == 0
