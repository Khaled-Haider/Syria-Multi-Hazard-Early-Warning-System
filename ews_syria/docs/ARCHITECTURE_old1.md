# Architecture

```
 Visitors ──► nginx (gzip, 30 s page cache, rate limit, stale-on-error)
                 │
                 ▼
            gunicorn (4 workers x 4 threads, stateless)
                 │ reads
                 ▼
        Redis cache  ◄── warmed/invalidated by ──┐
                 │ (miss)                         │
                 ▼                                │
        PostgreSQL ◄── writes ── scheduler: ingest + evaluate_alerts + prune
```

## Why it holds up under hundreds of simultaneous users
1. **Public pages never compute anything per visitor.** Each dataset (overview, map, chart, alerts)
   is built once, stored in Redis and shared; visitors get it in milliseconds.
2. **Updates are batched, not per request.** New data arrives through `ingest` / `evaluate_alerts`,
   which swap alerts in a single transaction, then refresh the cache. Readers never see half-updated state.
3. **Layers of fallback.** nginx serves a cached page for 30 s and serves a stale copy if the app
   fails; the app falls back to the database if Redis fails; `/healthz/` lets a load balancer restart
   or remove unhealthy instances.
4. **Stateless web tier.** No visitor sessions are stored. To handle more load, add `--workers` or
   run more `web` containers behind the same nginx / load balancer.
5. **Abuse protection.** Rate limiting per IP, validated query parameters (random codes cannot fill
   the cache), request recycling in gunicorn, connection reuse to PostgreSQL.
6. **Data stays small.** `prune_observations` removes old rows; indexes cover the dashboard queries.

## Code layers (each can change without touching the others)
| Layer | Location | Role |
|---|---|---|
| Catalogue | `hazards/catalog.py`, admin | hazards, sub-hazards, indicators, thresholds |
| Ingestion | `hazards/connectors/` | one small class per data source |
| Rules | `services/levels.py`, `services/alerting.py` | values → alert levels, open/close alerts |
| Read side | `services/summary.py`, `services/cache.py` | cached queries for pages and API |
| Presentation | `views.py`, `templates/`, `static/` | pages and `/api/v1/` JSON |

## How to extend
- **New hazard or sub-hazard:** add it in the admin (or `catalog.py` + `seed_demo --no-demo`). No code change.
- **New data source:** subclass `BaseConnector`, register it, run `python manage.py ingest <name>`.
- **Forecaster-issued alerts:** Admin → Alerts → Add (marked "manual", optional expiry).
- **New channel (SMS, email, WhatsApp, CAP/RSS feed, mobile app):** read `/api/v1/alerts/`
  or add a `notifications` app that subscribes to newly created `Alert` rows.
- **Arabic interface:** templates already carry Arabic names; add Django i18n (`{% trans %}`) and RTL CSS.
- **Boundary polygons:** admin 0-3 (OCHA COD-AB) are read from `syr_admin_boundaries.geojson/` (relative to the project) and served by `/api/v1/boundaries/?level=N`. Polygons link to alerts by `adm1_pcode`, using `ADM1_PCODES` in `catalog.py`. Alerts per district would need a district model (or PostGIS) later.
- **Roles:** use Django groups (e.g. forecasters may add alerts, data officers may add observations).
- **Background jobs at larger scale:** replace the scheduler loop with Celery beat; the commands are reusable tasks.
- **API stability:** `/api/v1/` is versioned; add `/api/v2/` instead of changing v1.
