"""Tests for geo.py."""
from __future__ import annotations

import geo


def test_most_specific_network_wins():
    assert geo.region_of("10.20.3.4") == "CN-EAST"
    assert geo.region_of("10.99.0.1") == "CN-NORTH"


def test_garbage_falls_back_to_default():
    assert geo.region_of("not-an-ip") == geo.DEFAULT_REGION
    assert geo.region_of(None) == geo.DEFAULT_REGION
    assert geo.region_of("8.8.8.8") == geo.DEFAULT_REGION
