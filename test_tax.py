"""Tests for tax.py."""
from __future__ import annotations

import tax


def test_tax_uses_bankers_rounding():
    # 50 * 13% = 6.5 -> 6 (half to even); 150 * 13% = 19.5 -> 20
    assert tax.tax_cents(50, "CN-EAST") == 6
    assert tax.tax_cents(150, "CN-EAST") == 20


def test_hk_is_tax_free():
    assert tax.tax_cents(10000, "HK") == 0
