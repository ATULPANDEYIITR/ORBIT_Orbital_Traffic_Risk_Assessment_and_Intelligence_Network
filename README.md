# ORBIT | Orbital Traffic Risk Assessment and Intelligence Network

ORBIT is a local-first orbital conjunction risk exploration prototype. It combines a mission-control dashboard, a synthetic orbital-object/event catalog, an explainable risk-index calculator, and a versioned FastAPI service.

> **Operational safety:** Every bundled object and conjunction is synthetic demonstration data. ORBIT does not ingest authoritative tracking data, propagate orbital states, model covariance, estimate a validated collision probability, or recommend avoidance maneuvers. Never use this prototype for flight safety, conjunction response, or operational decisions.

## Product capabilities

- Responsive dark dashboard with an event watchlist, risk filters, identifier search, detail view, KPI summary, and CSV export.
- Deterministic scenario calculator with a component-level explanation.
- FastAPI endpoints for health, configuration, objects, conjunction events, and scenario scoring.
- Strict Pydantic validation, bounded query pagination, a request-size guard, baseline security headers, and optional trusted-host validation.
- Unit and API tests, Ruff linting, Python-version CI, and a Docker image build.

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

Open http://127.0.0.1:8000. API reference: http://127.0.0.1:8000/docs. Health: http://127.0.0.1:8000/api/v1/health. The equivalent root launcher is `python main.py`.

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
| GET | /api/v1/health | Liveness and data mode. |
| GET | /api/v1/config | Public non-secret configuration. |
| GET | /api/v1/summary | Dashboard summary indicators. |
| GET | /api/v1/objects | Synthetic object catalog. |
| GET | /api/v1/conjunctions | Paginated events; supports risk, q, page, page_size. |
| GET | /api/v1/conjunctions/{event_id} | One event by ID. |
| POST | /api/v1/risk/score | Validate and score a hypothetical scenario. |

Example request:

```json
{
  "probability_of_collision": 0.00004,
  "miss_distance_km": 1.2,
  "relative_velocity_km_s": 12.5,
  "time_to_tca_hours": 6
}
```

## Risk-index model

Model version `heuristic-v1` returns a comparative 0–100 index. It combines a bounded logarithmic collision-probability component (60 points), a miss-distance proximity component (25 points), and a time-to-TCA urgency component (15 points). Relative velocity is validated and displayed but not weighted. Bands are LOW (<40), MODERATE (40–64.9), HIGH (65–84.9), and CRITICAL (85+). These are prototype display bands, not operational thresholds or a calibrated physical model.

Read [risk methodology](docs/RISK_METHODOLOGY.md) and [architecture](docs/ARCHITECTURE.md) before adapting the system.

## Development and verification

```bash
ruff check .
python -m pytest
python -m compileall -q src main.py
```

CI tests Python 3.11, 3.12, and 3.13, and builds the Docker image.

## Container usage

```bash
docker compose up --build -d
docker compose logs -f orbit
docker compose down
```

Default host mapping is 127.0.0.1:8000. Set ORBIT_EXTERNAL_PORT to change the host-side port. The image uses a non-root user; Compose adds a read-only root filesystem, a small temporary filesystem, dropped Linux capabilities, and no-new-privileges.

## Architecture

The browser uses vanilla HTML, CSS, and JavaScript with same-origin API calls. FastAPI exposes versioned endpoints; Pydantic validates inputs and outputs; the catalog service is read-only; and the scoring module is deterministic and stateless. There is no database, authentication, live tracking connector, orbital propagator, or deployment-provider binding.

## Troubleshooting

- **Port already in use:** set ORBIT_PORT for local use or ORBIT_EXTERNAL_PORT for Compose.
- **Import error:** activate the virtual environment and install with `python -m pip install -e .`.
- **Host rejected:** configure ORBIT_ALLOWED_HOSTS with the exact host names or leave it unset for local development.
- **No live object data:** this repository intentionally includes a synthetic catalog only.
- **Container fails health check:** inspect `docker compose logs orbit` and confirm the port is available.

## Governance

See [PLAN.md](PLAN.md), [PROGRESS.md](PROGRESS.md), [CHANGELOG.md](CHANGELOG.md), [SECURITY.md](SECURITY.md), and [CONTRIBUTING.md](CONTRIBUTING.md). The repository license status is unchanged.
