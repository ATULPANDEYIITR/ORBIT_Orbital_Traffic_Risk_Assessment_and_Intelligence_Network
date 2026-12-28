# API Reference

Base URL for local development: `http://127.0.0.1:8000`.

All endpoints are versioned under `/api/v1`. The browser-facing application and API are same-origin. Responses include an `X-Request-ID` header.

## System

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness: API process can answer requests. |
| GET | `/health/ready` | Readiness: local synthetic objects and events are loaded. |
| GET | `/config` | Public service name, version, score model, and data mode. |

## Catalog and analytics

| Method | Path | Purpose |
|---|---|---|
| GET | `/summary` | Dashboard summary. |
| GET | `/analytics` | Risk/data-quality/object-type distributions and score statistics. |
| GET | `/provenance` | Synthetic source and generation policy. |
| GET | `/objects` | All bundled object definitions. |
| GET | `/objects/{object_id}` | One object plus derived orbital estimates. |
| GET | `/conjunctions` | Filtered/paginated event list. |
| GET | `/conjunctions/{event_id}` | One event by identifier. |

### Conjunction filters

All filters are optional:

- `risk`: `LOW`, `MODERATE`, `HIGH`, or `CRITICAL`.
- `q`: case-insensitive event/object identifier substring, maximum 80 characters.
- `object_id`: match either primary or secondary object identifier, maximum 32 characters.
- `data_quality`: `HIGH`, `MEDIUM`, or `LOW`.
- `page`: 1–10,000; default 1.
- `page_size`: 1–100; default 20.

Example:

```text
GET /api/v1/conjunctions?object_id=OR-1001&data_quality=HIGH&page=1&page_size=20
```

### Object detail

The response contains `object`, `orbital_metrics`, and `metric_scope=ESTIMATE_ONLY`. Metric units are explicit in field names. The calculation and its limitations are documented in [ORBITAL_METRICS.md](ORBITAL_METRICS.md).

## Scenario analysis

| Method | Path | Purpose |
|---|---|---|
| POST | `/risk/score` | Validate and score one hypothetical scenario using heuristic-v1. |

Request body:

```json
{
  "probability_of_collision": 0.00004,
  "miss_distance_km": 1.2,
  "relative_velocity_km_s": 12.5,
  "time_to_tca_hours": 6
}
```

All fields are required. Unknown fields are rejected. Numeric values are bounded by the Pydantic input model. The response includes a 0–100 heuristic score, display band, component values, explanation, model version, and advisory.

## Error behavior

- `400`: malformed or duplicate Content-Length header.
- `413`: request body exceeds 16 KiB.
- `404`: event/object identifier not found.
- `422`: query or request-body validation failure.
- `503`: readiness check cannot find the in-memory synthetic catalog.

## Data and safety boundary

The catalog is synthetic and initialized in each application process. No external space-surveillance source is connected. Risk scores are comparative demonstration values, not calibrated collision probabilities. Orbital metrics are circular two-body estimates, not propagated ephemerides. The API is not suitable for flight-safety or collision-avoidance operations.
