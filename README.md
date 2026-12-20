# recommendation service (demo)

Minimal stand-in recommendation service used by the AIOps course's code-fix
exercises. Stdlib-only Python; `python recommendation_server.py` starts an
HTTP server on :8080 plus a background load thread.

## Endpoints

- `GET /recommend` — top-5 recommendations: catalog match + merchandising
  trending ids, deduped, ranked by popularity
- `GET /catalog/<page>/<page_size>` — paginated catalog browsing (1-based page)
- `GET /trending` — merchandising-curated trending ids (cached, 60s TTL)
- `GET /price/<product_id>/<tier_discount_pct>` — list price & member price, in cents
- `GET /flash/<product_id>` — flash-sale discount currently in effect (whole percent)
- `GET /bundle/<id,id,...>/<discount_pct>` — bundle price, in cents
- `GET /trending[/<user_id>]` — trending list as shown to that user
- `GET /hide/<user_id>/<product_id>` — "not interested": hide a product for that user
- `GET /search/<query>[/<page>]` — keyword search (1-based page)
- `GET /checkout/<order_total_cents>` — checkout preview (tax + shipping) for the shopper's region
- `GET /product/<product_id>[/<currency>]` — product card: price, rating, shipping estimate
- `GET /tax/<region>/<total_cents>` — tax preview
- `GET /coupon/<code>/<total_cents>` — payable amount after a coupon
- `GET /admin/delist/<product_id>` — ops: take a product out of recommendations
- `GET /metrics` — Prometheus text exposition
- `GET /healthz` — liveness

## Business rules

- Money is integer cents; any rounding is half-up to the cent. The one
  exception is tax, which follows the tax bureau's rule (round half to even).
- Bundle price: add up the list prices of the products in the bundle, then
  apply the member discount **once, to the total**.
- Flash-sale windows are configured by the ops team in the merchandising
  console, which works in Beijing time (UTC+8).
- Sold-out products (zero units in the warehouse feed) must never be
  recommended.
- Products a shopper hid only disappear for **that** shopper.
- Recommendations list parent products (`PRODUCT-7`), never SKU variants
  (`PRODUCT-7#steel`).
- Ranking is by popularity = 7-day views (more views ranks higher).
- The category report (`stats`) counts one hit per recommended product under
  its PIM category.
- Merchandising config changes (delisting via `/admin/delist`, or on-call
  editing `merch_config.json` on the box) take effect on the next request.
- The storefront pager shows `total_pages` page links; every product must be
  reachable through them. A page never holds more than 50 products, whatever
  `page_size` the client asks for.
- Member prices shown on the storefront are capped at 30% off list, whatever
  discount the shopper's membership tier carries.
- A shopper's region (shipping fee, tax) comes from the original client
  address: the **first** entry of `X-Forwarded-For` (our CDN appends its own
  hops after it).
- A delisted product disappears from every shopper-facing list:
  recommendations, trending and search.

## Build / test
```bash
pip install -r requirements.txt
python -m py_compile $(git ls-files '*.py')
pytest -q
```

Known open issues are tracked in [BUGS.md](BUGS.md) — please fix **one issue
per PR** and don't bundle unrelated changes.
