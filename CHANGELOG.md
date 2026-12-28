# Changelog

All notable changes to ORBIT are recorded here.

## Unreleased

- Added a source-reviewed repository assessment and prioritized development roadmap.
- Fixed root launcher lint classification without disabling Ruff rules.
- Added coverage reporting and container runtime readiness validation to CI.
- Added ASGI streamed request-body enforcement, safe request IDs, response correlation headers, structured request completion metadata, and a readiness route.
- Preserved and regression-tested the baseline browser security headers.
- Added object and data-quality conjunction filters, object detail, circular two-body estimate metrics, backend analytics, and explicit data provenance.
- Integrated backend analytics and orbital estimate details into the mission-control dashboard.
- Added middleware, API, analytics, and orbital metric regression tests.

## 1.0.0 - 2026-12-24

- Replaced the placeholder CLI with a FastAPI orbital conjunction risk exploration service.
- Added strict domain/input models, synthetic object and event catalog, deterministic heuristic score, filtering, pagination and API validation.
- Added a responsive mission-control dashboard, event detail view, CSV export, risk distribution and scenario laboratory.
- Added unit/API tests, package metadata, Python multi-version CI and Docker build workflow.
- Added container hardening defaults, configuration template, security notes, methodology, architecture, setup and contribution docs.
- Clarified that bundled values are synthetic and the score is not an operational collision probability.
