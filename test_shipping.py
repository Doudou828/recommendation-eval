"""Tests for shipping.py."""
from __future__ import annotations

import shipping


def test_first_kilo_is_base_fee():
    assert shipping.fee_cents("CN-EAST", 999) == 600
    assert shipping.fee_cents("CN-EAST", 1000) == 600


def test_extra_weight_is_charged_per_started_500g():
    assert shipping.fee_cents("CN-EAST", 1001) == 750
    assert shipping.fee_cents("CN-EAST", 2000) == 900


def test_free_shipping_mainland_only():
    assert shipping.fee_cents("CN-SOUTH", 500, order_total_cents=9900) == 0
    assert shipping.fee_cents("HK", 500, order_total_cents=50000) == 2500
