"""Tests for fx.py."""
from __future__ import annotations

import pytest

import fx


def test_same_currency_is_identity():
    assert fx.convert_cents(1999, "USD", "usd") == 1999


def test_cny_to_usd():
    # 10000 * 0.1376 = 1376
    assert fx.convert_cents(10000, "CNY", "USD") == 1376


def test_round_trip_is_close():
    usd = fx.convert_cents(123456, "CNY", "USD")
    back = fx.convert_cents(usd, "USD", "CNY")
    assert abs(back - 123456) <= 5


def test_unknown_currency():
    with pytest.raises(ValueError):
        fx.rate("XYZ")
