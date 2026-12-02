"""Tests for money.py."""
from __future__ import annotations

from fractions import Fraction

import money


def test_round_half_up():
    assert money.round_half_up(Fraction(9995, 10)) == 1000
    assert money.round_half_up(Fraction(9994, 10)) == 999
    assert money.round_half_up(Fraction(-25, 10)) == -3


def test_round_half_even():
    assert money.round_half_even(Fraction(5, 2)) == 2
    assert money.round_half_even(Fraction(7, 2)) == 4


def test_percent_of_is_exact():
    assert money.percent_of(999, 50) == Fraction(999, 2)


def test_format_and_parse_round_trip():
    assert money.format_cents(1999) == "¥19.99"
    assert money.format_cents(-5) == "-¥0.05"
    assert money.parse_price("¥19.99") == 1999
    assert money.parse_price("19.9") == 1990
    assert money.parse_price("1,234") == 123400
