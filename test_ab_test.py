"""Tests for ab_test.py."""
from __future__ import annotations

import ab_test


def test_assignment_is_deterministic():
    assert ab_test.assign("reco_layout", "u-42") == ab_test.assign("reco_layout", "u-42")


def test_weights_are_respected():
    counts = {"five": 0, "eight": 0}
    for i in range(5000):
        counts[ab_test.assign("reco_count", f"u{i}")] += 1
    assert 0.75 < counts["five"] / 5000 < 0.85
