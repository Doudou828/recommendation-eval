"""Tests for search.py."""
from __future__ import annotations

import search


def test_exact_title_word_beats_prefix():
    out = search.search("mug")
    assert out["results"][0] == "PRODUCT-7"


def test_brand_and_tag_match():
    assert set(search.search("hydra")["results"]) == {"PRODUCT-0", "PRODUCT-7"}
    assert "PRODUCT-2" in search.search("coffee")["results"]


def test_paging_is_disjoint_and_complete():
    full = search.search("outdoor kitchen", page_size=100)["results"]
    p1 = search.search("outdoor kitchen", page=1, page_size=2)["results"]
    p2 = search.search("outdoor kitchen", page=2, page_size=2)["results"]
    assert p1 + p2 == full[:4]
