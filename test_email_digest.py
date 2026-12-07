"""Tests for email_digest.py."""
from __future__ import annotations

import email_digest


def test_renders_known_products_and_skips_unknown():
    text = email_digest.render("Ann", ["PRODUCT-2", "NOPE", "PRODUCT-6"])
    assert "Ceramic Pour-Over Coffee Set" in text
    assert "Scented Soy Candle" in text
    assert "NOPE" not in text


def test_caps_items():
    text = email_digest.render("Bo", [f"PRODUCT-{i}" for i in range(10)])
    assert text.count("\n- ") == email_digest.MAX_ITEMS


def test_empty():
    assert "nothing new" in email_digest.render("Cy", [])
