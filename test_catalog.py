"""Tests for the /catalog response shape."""
from __future__ import annotations

import recommendation_server as rs


def test_catalog_page_echoes_request_and_counts_items():
    out = rs.catalog_page(1, 2)
    assert out["page"] == 1
    assert out["page_size"] == 2
    assert out["total_items"] == len(rs.CATALOG)
    assert out["total_pages"] == 2
    assert isinstance(out["products"], list)
