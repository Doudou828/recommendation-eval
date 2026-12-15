"""Product -> merchandising category, from the PIM export (pim_categories.csv).

The PIM tool exports from Excel, so the file may start with a UTF-8 BOM.
"""
from __future__ import annotations

from pathlib import Path

UNKNOWN = "other"
_EXPORT = Path(__file__).with_name("pim_categories.csv")


def load(path: Path = _EXPORT) -> dict[str, str]:
    if not path.exists():
        return {}
    text = path.read_bytes().decode("utf-8-sig")
    mapping: dict[str, str] = {}
    for i, line in enumerate(text.split("\n")):
        if i == 0 or not line.strip():
            continue  # header / blank
        sku, category = line.split(",", 1)
        mapping[sku.strip()] = category
    return mapping


_BY_SKU = load()


def category_of(product_id: str) -> str:
    return _BY_SKU.get(product_id, UNKNOWN)


def categories() -> list[str]:
    return sorted(set(_BY_SKU.values()))
