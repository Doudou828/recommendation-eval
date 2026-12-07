"""Tests for reviews.py."""
from __future__ import annotations

import pytest

import reviews


def test_bayesian_average_prefers_volume():
    for _ in range(2):
        reviews.add_rating("R-few", 5)
    for i in range(500):
        reviews.add_rating("R-many", 5 if i % 5 else 4)
    assert reviews.summary("R-many")["score"] > reviews.summary("R-few")["score"]


def test_empty_product():
    s = reviews.summary("R-none")
    assert s["count"] == 0 and s["average"] is None and s["score"] == reviews.PRIOR_MEAN


def test_rejects_bad_stars():
    with pytest.raises(ValueError):
        reviews.add_rating("R-x", 6)
