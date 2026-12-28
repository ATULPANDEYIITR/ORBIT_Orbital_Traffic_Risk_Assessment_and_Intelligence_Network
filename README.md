# ORBIT | Orbital Traffic Risk Assessment and Intelligence Network

ORBIT is a local-first orbital conjunction exploration prototype. It combines a mission-control dashboard, an explicitly synthetic orbital-object/event catalog, an explainable risk-index calculator, catalog analytics, and a versioned FastAPI service.

> **Operational safety:** Every bundled object and conjunction is synthetic demonstration data. ORBIT does not ingest authoritative tracking data, propagate orbital states, model covariance, estimate a validated collision probability, or recommend avoidance maneuvers. Derived orbital metrics are circular two-body estimates from altitude alone. Never use this prototype for flight safety, conjunction response, or operational decisions.

## Capabilities

- Responsive mission-control dashboard with event watchlist, risk filters, identifier search, enriched event details, KPIs, risk distributions, UTC clock, and CSV export.
- Scenario calculator with a deterministic, component-level risk explanation.
- Versioned FastAPI endpoints for health/readiness, catalog queries, object details, analytics, provenance, and scenario scoring.
- Conjunction filters by risk band, event/object identifier, and data-quality classification, with bounded pagination.
- Object-specific circular two-body estimates for orbital period, mean motion, and circular speed, with explicit assumptions and units.
- Catalog risk, data-quality, and object-type analytics derived from the local synthetic catalog.
- Streamed request-body size enforcement, validated request IDs, response correlation headers, structured request completion records, security headers, and optional trusted-host validation.
- Unit/API/security tests, Python-version CI, coverage artifacts, bytecode checks, and Docker runtime readiness smoke validation.

## Requirements

Python 3.11 or later and pip. Docker Engine with the Compose plugin is optional.

## Quick start

Create and activate a virtual environment:

```powershell
# Windows PowerShell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
python -m venv .venv
source .venv/bin/activate
```

Install and run:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m orbit
```

Open http://127.0.0.1:8000. API reference: http://127.0.0.1:8000/docs. Liveness: http://127.0.0.1:8000/api/v1/health. Readiness: http://127.0.0.1:8000/api/v1/health/ready. The root launcher `python main.py` delegates to the installed package entry point.

## Configuration

The application reads environment variables directly. It does not automatically load a .env file. Use .env.example as a reference.

| Variable | Default | Description |
|---|---|---|
| ORBIT_HOST | 127.0.0.1 | Bind address; use loopback for local use. |
| ORBIT_PORT | 8000 | HTTP port. |
| ORBIT_RELOAD | false | Development reload; keep false in production. |
| ORBIT_LOG_LEVEL | info | Uvicorn log level. |
| ORBIT_ALLOWED_HOSTS | unset | Optional comma-separated host allowlist. |

For a container, the service binds to 0.0.0.0 inside the container. Compose publishes it only on host loopback by default. Put a TLS reverse proxy and appropriate network controls in front of any remote instance.

## API reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/v1/health | Liveness probe. |
| GET | /api/v1/health/ready | Readiness probe for the in-memory catalog. |
| GET | /api/v1/config | Public non-secret service configuration. |
| GET | /api/v1/summary | Dashboard summary indicators. |
| GET | /api/v1/analytics | Risk, data-quality, object-type, and score aggregations. |
| GET | /api/v1/provenance | Synthetic data source, process generation time, and limitations. |
| GET | /api/v1/objects | Synthetic object catalog. |
| GET | /api/v1/objects/{object_id} | Object detail and circular-orbit metric estimates. |
| GET | /api/v1/conjunctions | Filtered and paginated event catalog. |
| GET | /api/v1/conjunctions/{event_id} | One synthetic event by ID. |
| POST | /api/v1/risk/score | Validate and score a hypothetical scenario. |

Conjunction listing supports optional `risk`, `q`, `object_id`, and `data_quality` filters plus `page` and `page_size`. Search is case-insensitive for object identifiers. Pagination is bounded to 100 records per page.

Example query:

```text
GET /api/v1/conjunctions?object_id=OR-1001&data_quality=HIGH&page=1&page_size=20
```

Example scoring request:

```json
{
  "probability_of_collision": 0.00004,
  "miss_distance_km": 1.2,
  "relative_velocity_km_s": 12.5,
  "time_to_tca_hours": 6
}
```

All HTTP responses include an `X-Request-ID` correlation header. A valid caller-supplied identifier is retained; invalid values are replaced with a generated identifier. See [API reference](docs/API_REFERENCE.md).

## Risk-index model

Model version `heuristic-v1` returns a comparative 0–100 index. It combines a bounded logarithmic collision-probability component (60 points), a miss-distance proximity component (25 points), and a time-to-TCA urgency component (15 points). Relative velocity is validated and displayed but not weighted. Bands are LOW (<40), MODERATE (40–64.9), HIGH (65–84.9), and CRITICAL (85+). These are prototype display bands, not operational thresholds or a calibrated physical model.

Read [risk methodology](docs/RISK_METHODOLOGY.md) and [derived orbital metrics](docs/ORBITAL_METRICS.md) before adapting the system.

## Development and verification

```bash
ruff check .
python -m pytest --cov=orbit --cov-report=term-missing --cov-report=xml
python -m compileall -q src main.py
node --check src/orbit/web/app.js
```

CI targets Python 3.11, 3.12, and 3.13. It publishes per-version coverage reports and builds and starts the container to verify the readiness endpoint.

## Container usage

```bash
docker compose up --build -d
docker compose logs -f orbit
docker compose down
```

Default host mapping is 127.0.0.1:8000. Set ORBIT_EXTERNAL_PORT to change the host-side port. The image uses a non-root user; Compose adds a read-only root filesystem, a small temporary filesystem, dropped Linux capabilities, and no-new-privileges.

## Architecture

The browser uses vanilla HTML, CSS, and JavaScript with same-origin API calls. FastAPI exposes versioned endpoints; Pydantic validates inputs and outputs; dedicated ASGI middleware enforces streamed body limits and request correlation; catalog services provide read-only filters and summaries; analytics aggregate the synthetic dataset; orbital estimates are isolated from the risk score; and scoring remains deterministic and stateless.

There is no database, authentication, authorization, rate limiting, live tracking connector, orbital propagator, or deployment-provider binding. The catalog is initialized in memory by each application process. See [architecture](docs/ARCHITECTURE.md) and [operational notes](docs/SECURITY.md).

## Troubleshooting

- **Port already in use:** set ORBIT_PORT for local use or ORBIT_EXTERNAL_PORT for Compose.
- **Import error:** activate the virtual environment and install with `python -m pip install -e .`.
- **Host rejected:** configure ORBIT_ALLOWED_HOSTS with exact host names or leave it unset for local development.
- **No live object data:** this repository intentionally includes a synthetic catalog only.
- **Container fails readiness:** inspect `docker compose logs orbit` and confirm the port is available.

## Governance

See [PLAN.md](PLAN.md), [PROGRESS.md](PROGRESS.md), [CHANGELOG.md](CHANGELOG.md), [SECURITY.md](SECURITY.md), [CONTRIBUTING.md](CONTRIBUTING.md), and [development roadmap](docs/DEVELOPMENT_ROADMAP.md). The repository license status is unchanged.
