"""Admin operations on the merchandising config.

Delisting takes a product off every shopper-facing list (recommendations,
trending, search) from the next request on.
"""
from __future__ import annotations

import json
import os
import tempfile

import audit_log
import merch_config


def _write(cfg: dict) -> None:
    path = merch_config.config_path()
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".merch-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, sort_keys=True)
    os.replace(tmp, path)  # atomic: readers never see a half-written file


def delist(product_id: str, actor: str = "ops") -> list[str]:
    cfg = dict(merch_config.get_config())
    cfg["delisted"] = sorted(set(cfg.get("delisted", [])) | {product_id})
    _write(cfg)
    audit_log.record(actor, "delist", product=product_id)
    return cfg["delisted"]


def relist(product_id: str, actor: str = "ops") -> list[str]:
    cfg = dict(merch_config.get_config())
    cfg["delisted"] = sorted(set(cfg.get("delisted", [])) - {product_id})
    _write(cfg)
    audit_log.record(actor, "relist", product=product_id)
    return cfg["delisted"]
