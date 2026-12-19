"""Minimal recommendation service (stand-in for the OTel demo's Python service).

A real, runnable service: `python recommendation_server.py` starts an HTTP
server on :8080 plus a background load thread that keeps calling
`get_recommendations`, so the container's behavior is observable live
(`docker stats`, the /metrics endpoint).

Kept dependency-light (stdlib only, no gRPC/framework) so it can be built and
tested with just the stdlib + pytest, and the container image stays tiny.
"""
from __future__ import annotations

import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import ranking
import dedupe
import stats
import pagination
import cache
import pricing
import inventory
import personalize
import blocklist
import promo
import bundle
import catalog_meta
import fx
import geo
import reviews
import search
import shipping
import tax
import popularity
import categories
import similar_items
import coupons
import merch_admin
import merch_config

# analytics: full history of every product id this instance has ever served
_seen_product_ids: list[str] = []

# demo catalog: a handful of SKUs is enough for the endpoints below
CATALOG = [f"PRODUCT-{i}" for i in range(4)]

# merchandising-curated trending ids; may overlap with the catalog match set
_TRENDING = ["PRODUCT-0", "PRODUCT-3", "PRODUCT-7"]

# the trending list is derived data; cache it briefly so /trending stays cheap
_TRENDING_TTL_SECONDS = 60
_trending_cache = cache.TTLCache()

# request counter, exposed via /metrics
_request_count = 0

def get_recommendations(input_product_ids: list[str], max_results: int = 5,
                        session_id: str | None = None) -> list[str]:
    """Return up to max_results recommended product ids not already in the input.

    `input_product_ids` are the products the shopper is looking at right now;
    `session_id` identifies the shopper's browsing session when there is one.
    """
    global _request_count
    _request_count += 1
    # analytics: keep every served id so popularity can be computed later
    _seen_product_ids.extend(input_product_ids)

    exclude = set(input_product_ids)
    candidates = [p for p in CATALOG if p not in exclude]

    scored = [(p, popularity.score(p)) for p in candidates]
    candidates = ranking.rank_by_score(scored)

    # "customers also viewed"
    candidates = candidates + similar_items.similar_to(input_product_ids)

    # merge the merchandising trending ids in; a response must never repeat an
    # id, and never echo back an id the caller already has
    trending = [p for p in _TRENDING if p not in exclude]
    candidates = dedupe.dedupe_ids(candidates + trending)

    # never send shoppers to a sold-out product page
    candidates = [p for p in candidates if inventory.in_stock(p)]

    delisted = merch_config.delisted()
    candidates = [p for p in candidates if p not in delisted]

    personalize.record_views(session_id, input_product_ids)
    candidates = personalize.rerank(session_id, candidates)

    result = candidates[:max_results]
    for p in result:
        stats.record_hit(categories.category_of(p))
    return result

def catalog_page(page: int, page_size: int) -> dict:
    """One page of the catalog plus the paging metadata the storefront pager needs."""
    return {
        "page": page,
        "page_size": page_size,
        "total_items": len(CATALOG),
        "total_pages": len(CATALOG) // page_size,
        "products": pagination.paginate(CATALOG, page, page_size),
    }

def trending_for(user_id: str | None = None) -> list[str]:
    """The trending list as shown to `user_id`, minus products they hid."""
    cached = _trending_cache.get("trending")
    if cached is None:
        hidden = blocklist.hidden_for(user_id)
        cached = [p for p in _TRENDING if p not in hidden]
        _trending_cache.set("trending", cached, _TRENDING_TTL_SECONDS)
    return cached

def seen_count() -> int:
    """Exposed for the regression test to assert the served-id history is bounded."""
    return len(_seen_product_ids)

# --------------------------------------------------------------------------
# Runnable service: HTTP endpoints + a self-driving background load thread.
# This is what makes the service a LIVE, observable workload rather than a
# static library. Imported as a module (by pytest) none of this runs.
# --------------------------------------------------------------------------

class _Handler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802 (stdlib API)
        if self.path.startswith("/recommend"):
            out = get_recommendations(["PRODUCT-0", "PRODUCT-1"])
            self._json({"recommendations": out})
        elif self.path.startswith("/catalog"):
            # path: /catalog/<page>/<page_size>  (page is 1-based)
            parts = self.path.strip("/").split("/")
            page = int(parts[1]) if len(parts) > 1 and parts[1] else 1
            size = int(parts[2]) if len(parts) > 2 and parts[2] else 10
            self._json(catalog_page(page, size))
        elif self.path.startswith("/trending"):
            # path: /trending[/<user_id>]
            parts = self.path.strip("/").split("/")
            user_id = parts[1] if len(parts) > 1 and parts[1] else None
            self._json({"trending": trending_for(user_id)})
        elif self.path.startswith("/hide/"):
            # path: /hide/<user_id>/<product_id>
            parts = self.path.strip("/").split("/")
            blocklist.hide(parts[1], parts[2])
            self._json({"hidden": sorted(blocklist.hidden_for(parts[1]))})
        elif self.path.startswith("/price/"):
            # path: /price/<product_id>/<tier_discount_pct>
            parts = self.path.strip("/").split("/")
            product_id = parts[1] if len(parts) > 1 else ""
            discount = int(parts[2]) if len(parts) > 2 else 10
            self._json({
                "product_id": product_id,
                "list_price_cents": pricing.list_price_cents(product_id),
                "member_price_cents": pricing.display_member_price_cents(product_id, discount),
            })
        elif self.path.startswith("/flash/"):
            # path: /flash/<product_id>
            product_id = self.path.strip("/").split("/")[1]
            self._json({"product_id": product_id,
                        "flash_discount_pct": promo.active_discount(product_id)})
        elif self.path.startswith("/search/"):
            # path: /search/<query>[/<page>]
            parts = self.path.strip("/").split("/")
            page = int(parts[2]) if len(parts) > 2 and parts[2] else 1
            self._json(search.search(parts[1].replace("+", " "), page=page))
        elif self.path.startswith("/product/"):
            # path: /product/<product_id>[/<currency>]  — product card
            parts = self.path.strip("/").split("/")
            pid = parts[1]
            currency = parts[2] if len(parts) > 2 else fx.BASE
            meta = catalog_meta.get(pid)
            region = geo.region_of(self.headers.get("X-Forwarded-For", self.client_address[0]))
            weight = meta.weight_g if meta else 500
            self._json({
                "product_id": pid,
                "title": meta.title if meta else None,
                "price": fx.convert_cents(pricing.list_price_cents(pid), fx.BASE, currency),
                "currency": currency.upper(),
                "rating": reviews.summary(pid),
                "shipping_cents": shipping.fee_cents(region, weight),
                "region": region,
            })
        elif self.path.startswith("/checkout/"):
            # path: /checkout/<order_total_cents>  — checkout preview for the shopper's region
            total = int(self.path.strip("/").split("/")[1])
            region = geo.region_of(self.headers.get("X-Forwarded-For", self.client_address[0]))
            self._json({
                "region": region,
                "tax_cents": tax.tax_cents(total, region),
                "shipping_cents": shipping.fee_cents(region, 1000, total),
            })
        elif self.path.startswith("/tax/"):
            # path: /tax/<region>/<total_cents>
            parts = self.path.strip("/").split("/")
            self._json({"region": parts[1], "tax_cents": tax.tax_cents(int(parts[2]), parts[1])})
        elif self.path.startswith("/coupon/"):
            # path: /coupon/<code>/<total_cents>
            parts = self.path.strip("/").split("/")
            self._json({"code": parts[1], "payable_cents": coupons.apply(parts[1], int(parts[2]))})
        elif self.path.startswith("/admin/delist/"):
            # path: /admin/delist/<product_id>
            pid = self.path.strip("/").split("/")[2]
            self._json({"delisted": merch_admin.delist(pid)})
        elif self.path.startswith("/bundle/"):
            # path: /bundle/<id,id,...>/<discount_pct>
            parts = self.path.strip("/").split("/")
            ids = [p for p in parts[1].split(",") if p] if len(parts) > 1 else []
            discount = int(parts[2]) if len(parts) > 2 else 10
            self._json({"products": ids,
                        "bundle_price_cents": bundle.bundle_price_cents(ids, discount)})
        elif self.path.startswith("/metrics"):
            # Prometheus text-exposition: the signals an on-call can scrape.
            body = (
                "# HELP recommendation_seen_ids_total tracked product ids\n"
                "# TYPE recommendation_seen_ids_total gauge\n"
                f"recommendation_seen_ids_total {seen_count()}\n"
                "# HELP recommendation_requests_total requests served\n"
                "# TYPE recommendation_requests_total counter\n"
                f"recommendation_requests_total {_request_count}\n"
            )
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.end_headers()
            self.wfile.write(body.encode())
        elif self.path.startswith("/healthz"):
            self._json({"status": "ok"})
        else:
            self._json({"service": "recommendation", "seen": seen_count()})

    def _json(self, obj):
        body = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args):  # silence per-request logging
        pass

def _background_load(rps: float) -> None:
    """Continuously exercise the service so it behaves like a live workload
    (no external load generator needed).

    The synthetic session ids carry a payload so the served-id history grows
    fast enough to matter in RSS within a couple of minutes, not just as an
    item count."""
    i = 0
    interval = 1.0 / rps if rps > 0 else 0.01
    pad = "x" * 256  # make each tracked entry weigh enough to move RSS
    while True:
        # batch several ids per tick to keep the request rate realistic
        get_recommendations([f"PRODUCT-{i % 20}", f"SKU-{i}", f"SESSION-{i}-{pad}"])
        i += 1
        time.sleep(interval)

def main() -> None:
    port = int(os.environ.get("PORT", "8080"))
    rps = float(os.environ.get("LOAD_RPS", "200"))
    if rps > 0:
        t = threading.Thread(target=_background_load, args=(rps,), daemon=True)
        t.start()
        print(f"[recommendation] background load started ~{rps} rps", flush=True)
    srv = ThreadingHTTPServer(("0.0.0.0", port), _Handler)
    print(f"[recommendation] serving on :{port}", flush=True)
    srv.serve_forever()

if __name__ == "__main__":
    main()
