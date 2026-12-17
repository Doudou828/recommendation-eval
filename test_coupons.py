"""Tests for coupons.py."""
from __future__ import annotations

import pytest

import coupons


def test_amount_coupon_never_goes_negative():
    assert coupons.apply("MINUS20", 5000) == 3000
    assert coupons.apply("MINUS20", 1500) == 0


def test_percent_coupon():
    assert coupons.apply("save15", 2000) == 1700


def test_unknown_code():
    with pytest.raises(coupons.UnknownCoupon):
        coupons.apply("FREE", 100)
