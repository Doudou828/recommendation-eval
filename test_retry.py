"""Tests for retry.py."""
from __future__ import annotations

import pytest

import retry


def test_succeeds_after_transient_failures():
    calls = {"n": 0}

    @retry.retry(attempts=3, sleep=lambda s: None)
    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise ConnectionError("boom")
        return "ok"

    assert flaky() == "ok"
    assert calls["n"] == 3


def test_gives_up():
    @retry.retry(attempts=2, sleep=lambda s: None)
    def always():
        raise ConnectionError("down")

    with pytest.raises(retry.RetryError):
        always()


def test_backoff_is_capped():
    assert retry.backoff_delays(6, base_s=1, cap_s=4, jitter=False) == [1, 2, 4, 4, 4]
