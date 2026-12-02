"""Tests for feature_flags.py."""
from __future__ import annotations

import feature_flags


def test_full_and_zero_rollout():
    assert feature_flags.enabled("reviews_widget")
    assert not feature_flags.enabled("new_checkout_banner", "u1")
    assert not feature_flags.enabled("no_such_flag", "u1")


def test_partial_rollout_is_stable_and_roughly_sized():
    users = [f"user-{i}" for i in range(2000)]
    on = [u for u in users if feature_flags.enabled("similar_items_v2", u)]
    assert 400 < len(on) < 600
    assert all(feature_flags.enabled("similar_items_v2", u) for u in on[:50])
