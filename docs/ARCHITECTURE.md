# Architecture

## Runtime components

- **Browser UI:** static HTML, CSS, and JavaScript served by FastAPI. Uses same-origin JSON requests and no third-party runtime assets.
- **API layer:** FastAPI routes expose health/readiness, summary, analytics, provenance, objects, conjunctions, and scenario scoring.
- **ASGI middleware:** `RequestSizeLimitMiddleware` enforces the configured body budget using both Content-Length and streamed bytes. `RequestContextMiddleware` validates/generates request IDs, echoes them, preserves response security headers, and logs request completion metadata.
- **Domain layer:** strict Pydantic models and enums for objects, conjunctions, risk assessments, derived orbital metrics, and risk/data-quality classifications.
- **Catalog:** seven synthetic object definitions and six synthetic conjunction scenarios generated in memory when each process imports the catalog.
- **Catalog services:** read-only conjunction filters, sorting, bounded pagination, object lookup, and summary aggregation.
- **Analytics:** risk-band, data-quality, and object-type distributions plus summary statistics over the synthetic catalog.
- **Orbital estimates:** circular two-body calculations isolated in `orbital.py`; no orbit propagation or encounter-plane analysis.
- **Scoring:** pure deterministic heuristic function returning a bounded score and component explanations.
- **Packaging/runtime:** Python package metadata, Uvicorn launcher, Dockerfile, hardened Compose baseline, and GitHub Actions quality/container checks.

## Request flow

1. Browser fetches health, summary, conjunction events, and backend analytics.
2. API middleware attaches request context and applies request-body controls.
3. API validates query parameters and serializes Pydantic models.
4. Catalog services filter/sort the process-local synthetic events.
5. Object detail requests derive circular two-body estimates from altitude and return explicit assumptions.
6. Scenario requests are scored by `heuristic-v1`; orbital estimates do not modify the risk score.
7. Browser renders results and can export the currently filtered event list as CSV.

## API boundaries

- `GET /api/v1/health` is a liveness response.
- `GET /api/v1/health/ready` checks that the local in-memory catalog is initialized.
- `GET /api/v1/analytics` aggregates only bundled demonstration values.
- `GET /api/v1/provenance` identifies the bundled source, process generation time, and non-operational limitations.
- `GET /api/v1/objects/{object_id}` returns a catalog object and explicitly qualified orbital estimates.
- `GET /api/v1/conjunctions` supports risk, text, object, and data-quality filters.

## Explicitly out of scope

Live TLE/ephemeris ingestion, SGP4 or numerical orbit propagation, covariance propagation, conjunction screening, maneuver analysis, identity management, persistence, rate limiting, and third-party deployment. These require separate authoritative data sources, domain validation, security design, operational governance, and acceptance criteria.
