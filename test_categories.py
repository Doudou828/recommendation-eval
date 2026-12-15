"""Tests for categories.py."""
from __future__ import annotations

import categories


def test_load_skips_header_and_handles_bom(tmp_path):
    p = tmp_path / "export.csv"
    p.write_bytes("﻿sku,category\nA-1,toys\nA-2,books\n".encode("utf-8"))
    assert categories.load(p) == {"A-1": "toys", "A-2": "books"}


def test_unknown_product():
    assert categories.category_of("NOPE") == categories.UNKNOWN


def test_missing_export_is_empty(tmp_path):
    assert categories.load(tmp_path / "missing.csv") == {}
