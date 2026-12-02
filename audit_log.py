"""In-process audit trail for admin actions (delist, cache refresh, price overrides).

Bounded: only the most recent entries are kept; the log shipper scrapes
/admin/audit every minute, so older entries already live in the log store.
"""
from __future__ import annotations

import threading
import time
from collections import deque
from typing import Any

MAX_ENTRIES = 1000

_entries: deque[dict[str, Any]] = deque(maxlen=MAX_ENTRIES)
_lock = threading.Lock()


def record(actor: str, action: str, **detail: Any) -> dict[str, Any]:
    entry = {"ts": time.time(), "actor": actor, "action": action, "detail": detail}
    with _lock:
        _entries.append(entry)
    return entry


def recent(limit: int = 50, action: str | None = None) -> list[dict[str, Any]]:
    with _lock:
        items = list(_entries)
    if action:
        items = [e for e in items if e["action"] == action]
    return items[-limit:][::-1]
