"""Tests for audit_log.py."""
from __future__ import annotations

import audit_log


def test_recent_is_newest_first_and_filtered():
    audit_log.record("ops", "delist", product="P-1")
    audit_log.record("ops", "refresh")
    audit_log.record("ops", "delist", product="P-2")
    got = audit_log.recent(action="delist", limit=2)
    assert [e["detail"]["product"] for e in got] == ["P-2", "P-1"]


def test_log_is_bounded():
    for i in range(audit_log.MAX_ENTRIES + 10):
        audit_log.record("bot", "noop", i=i)
    assert len(audit_log.recent(limit=10**6)) == audit_log.MAX_ENTRIES
