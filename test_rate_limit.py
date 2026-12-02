"""Tests for rate_limit.py."""
from __future__ import annotations

import rate_limit


class FakeClock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def test_burst_then_refill():
    clock = FakeClock()
    b = rate_limit.TokenBucket(rate_per_s=2, burst=3, clock=clock)
    assert [b.allow() for _ in range(4)] == [True, True, True, False]
    clock.t += 0.5
    assert b.allow()
    assert not b.allow()


def test_keys_are_independent():
    clock = FakeClock()
    lim = rate_limit.PerKeyLimiter(rate_per_s=1, burst=1, clock=clock)
    assert lim.allow("a") and lim.allow("b")
    assert not lim.allow("a")
