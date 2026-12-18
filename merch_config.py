"""Merchandising config: products delisted by ops, homepage slot count.

Lives in merch_config.json next to the service (path overridable with the
MERCH_CONFIG env var). Ops change it through /admin/delist, and on-call
sometimes edits the file on the box directly.
"""
from __future__ import annotations

import functools
import json
import os
from pathlib import Path

DEFAULTS = {"delisted": [], "homepage_slots": 5}


def config_path() -> Path:
    return Path(os.environ.get("MERCH_CONFIG") or Path(__file__).with_name("merch_config.json"))


@functools.lru_cache(maxsize=1)
def get_config() -> dict:
    # read on every recommendation request -> parse once
    path = config_path()
    if not path.exists():
        return dict(DEFAULTS)
    return {**DEFAULTS, **json.loads(path.read_text(encoding="utf-8"))}


def delisted() -> set[str]:
    return set(get_config().get("delisted", []))
