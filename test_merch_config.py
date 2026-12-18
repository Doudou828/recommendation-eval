"""Tests for merch_config.py / merch_admin.py."""
from __future__ import annotations

import json

import merch_admin
import merch_config


def test_defaults_when_file_missing(tmp_path, monkeypatch):
    monkeypatch.setenv("MERCH_CONFIG", str(tmp_path / "none.json"))
    merch_config.get_config.cache_clear()
    assert merch_config.get_config()["homepage_slots"] == 5
    merch_config.get_config.cache_clear()


def test_delist_writes_file_atomically(tmp_path, monkeypatch):
    path = tmp_path / "merch.json"
    path.write_text(json.dumps({"delisted": ["PRODUCT-9"]}))
    monkeypatch.setenv("MERCH_CONFIG", str(path))
    merch_config.get_config.cache_clear()
    assert merch_admin.delist("PRODUCT-4") == ["PRODUCT-4", "PRODUCT-9"]
    assert json.loads(path.read_text())["delisted"] == ["PRODUCT-4", "PRODUCT-9"]
    assert not list(tmp_path.glob(".merch-*"))
    merch_config.get_config.cache_clear()
