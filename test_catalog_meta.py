"""Tests for catalog_meta.py."""
from __future__ import annotations

import catalog_meta


def test_lookup():
    assert catalog_meta.get("PRODUCT-1").brand == "Sonix"
    assert catalog_meta.get("NOPE") is None


def test_by_tag():
    assert catalog_meta.by_tag("coffee") == ["PRODUCT-2"]
