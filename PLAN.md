# ORBIT Delivery Plan

## Purpose

Deliver a local-first orbital conjunction risk exploration and intelligence prototype. Maintain a strict boundary between synthetic demonstration output and authoritative operational space-safety data.

## Definition of done

- [x] Clear product scope and operational-use warning.
- [x] Validated orbital object and conjunction domain models.
- [x] Deterministic, bounded and explainable scenario risk index.
- [x] Read-only synthetic catalog with filtering and pagination.
- [x] Responsive dashboard with search, risk filter, event details, KPI cards and CSV export.
- [x] Versioned API, health endpoint, input validation and baseline response protections.
- [x] Unit and API regression tests.
- [x] Reproducible Python package metadata and local launcher.
- [x] Docker image and hardened Compose defaults.
- [x] CI workflow for lint, tests, bytecode compilation and container build.
- [x] Setup, API, architecture, methodology, security and contribution documentation.
- [ ] GitHub Actions results verified after push.
- [ ] Fresh remote clone verified by README-only steps.
- [ ] Hosted deployment and release tag, subject to platform access and credentials.

## Prioritized milestones

1. **Foundation:** package structure, strict models, deterministic score, synthetic catalog and API.
2. **Product interface:** mission-control dashboard, responsive layout, search/filter, event detail, CSV export and scenario lab.
3. **Reliability:** tests, errors, bounds, request-size checks, security headers and package metadata.
4. **Delivery:** Docker, Compose, CI and operating documentation.
5. **Release validation:** remote CI, fresh clone and provider deployment where access exists.

## Decisions and constraints

- No external tracking API, paid service, database, login system or live data source is invented.
- Demonstration data is explicitly marked synthetic and generated locally.
- Score is a heuristic index, not a probability of collision or an operational alert threshold.
- No repository visibility, license, production resources or existing user data are changed.
