# Architecture

## Components

- **Browser UI:** static HTML, CSS and JavaScript served by FastAPI. Uses same-origin JSON requests; no third-party runtime assets.
- **API layer:** FastAPI routes, response models, health/config endpoints, query limits and request protections.
- **Domain layer:** strict Pydantic models and enums for objects, conjunctions and risk assessments.
- **Catalog service:** deterministic synthetic examples, read-only filters, sorting and summary metrics.
- **Scoring module:** pure deterministic function returning a bounded score and component explanations.
- **Packaging/runtime:** Python package metadata, Uvicorn launcher, Dockerfile, hardened Compose baseline and GitHub Actions CI.

## Request flow

1. Browser fetches health, summary and paginated conjunction events.
2. API validates query parameters and serializes Pydantic models.
3. Scenario form posts a strict JSON payload to the scoring endpoint.
4. Scoring returns component values, a band and advisory text.
5. Browser renders the response and can export the selected catalog view as CSV.

## Explicitly out of scope

Live TLE/ephemeris ingestion, orbit propagation, covariance propagation, conjunction screening, maneuver analysis, identity management, persistence and third-party deployment. Those require separate architecture, authoritative data, domain validation, security review and operational governance.
