# ORBIT Repository Assessment — 2026-12-28

## Scope and evidence

Assessment performed against the public `main` branch at commit `97955d6245e26f2fa1539ec3be26743e5a2c565e` on 2026-12-28. The recursive Git tree was complete (40 entries; 23 files). The review covered the Python package, browser assets, tests, project metadata, Docker/Compose files, workflow, README, and architecture, methodology, security, contribution, plan, progress, and changelog documentation.

This is a source/configuration review through GitHub. No local checkout, runtime shell, database, dependency scanner, or deployed environment was available during this assessment. Therefore, static observations are distinguished from GitHub Actions evidence below.

## Current architecture and capabilities

- Python package targeting Python 3.11+, FastAPI, Uvicorn, and Pydantic v2.
- Browser UI is vanilla HTML, CSS, and JavaScript served from `src/orbit/web`; API calls are same-origin.
- Domain models cover orbital objects, conjunction events, risk assessments, data quality, and display bands.
- The catalog has seven synthetic objects and six synthetic events created at process import, with TCA times relative to the process import time.
- `heuristic-v1` produces a bounded, deterministic 0–100 comparative index from collision-probability, miss-distance, and time-to-TCA components. Relative velocity is validated and displayed, but not weighted.
- API routes expose health, public configuration, summary, objects, conjunction listing/detail, and scenario scoring.
- Existing UI includes search/filter, event details, KPIs, risk distribution, scenario scoring, UTC clock, and CSV export.
- Tests cover scoring, API basics, CLI environment configuration, basic security headers, input validation, pagination bounds, and selected static assets.
- Delivery files include a Dockerfile, loopback-bound hardened Compose service, and Python 3.11/3.12/3.13 CI matrix with a Docker build job.
- Documentation clearly states that the bundled data is synthetic and the heuristic is not operationally validated.

## Repository inventory

```text
.github/workflows/ci.yml
docs/{ARCHITECTURE,RISK_METHODOLOGY,SECURITY}.md
src/orbit/{api,catalog,cli,models,scoring,service}.py
src/orbit/web/{index.html,app.css,app.js}
tests/{test_api,test_main,test_scoring}.py
Dockerfile, docker-compose.yml, pyproject.toml, requirements.txt
README.md, PLAN.md, PROGRESS.md, CHANGELOG.md, SECURITY.md, CONTRIBUTING.md
```

No frontend framework, database, migrations, authentication module, external data connector, task queue, or hosted deployment configuration exists. Those are not assumed to exist.

## Verified delivery status

- GitHub repository is public, not archived, and the connected identity has admin, maintain, and push permissions.
- Default branch is `main`; visible branches at assessment time were `main` and `backup-before-agent`.
- No pull requests were returned for this repository.
- Main head: `97955d6245e26f2fa1539ec3be26743e5a2c565e`.
- GitHub Actions run for that head failed in all three Python matrix jobs at `ruff check .`, identifying `I001` (unsorted import block) in `main.py`. Pytest and compile steps were skipped. The Docker image build job passed.
- The prior push workflow run was cancelled. Its four jobs were cancelled.
- The workflow uses GitHub-hosted Actions; no local test execution is claimed by this assessment.

## Findings and risk register

| Priority | Finding | Impact / treatment |
|---|---|---|
| P0 | Ruff import-order failure in `main.py` | Current CI matrix fails before tests. Fix and verify remotely. |
| P0 | Request-size guard trusts `Content-Length` | Chunked/missing-length request bodies are not independently bounded. Add ASGI receive-byte enforcement. |
| P1 | No request correlation identifier | Harder to trace errors across client/API logs. Add validated request IDs and response echo. |
| P1 | No structured request completion log | Limited operational visibility. Log method, path, status, request ID, and elapsed time without payloads. |
| P1 | No readiness endpoint | Liveness is present but readiness semantics are not separated. |
| P1 | Limited conjunction filters | Add object identifier and data-quality filters without changing current defaults. |
| P1 | No object-specific detail API | UI/API consumers cannot retrieve one catalog object independently. |
| P1 | No derived orbital metrics | Add clearly labeled circular two-body estimates, not propagation or operational values. |
| P1 | No backend analytics endpoint | Move reusable risk/data-quality aggregation into tested domain code. |
| P1 | No dedicated provenance endpoint | Expose synthetic source, generation policy, and model limitation explicitly. |
| P1 | Only 19 tests by prior project progress note; no coverage gate | Add focused analytics, orbital-estimate, middleware, and API regression tests; measure coverage. |
| P2 | No database or migrations | Historical persistence is unavailable; defer until durable-data requirements and source governance are defined. |
| P2 | No external telemetry adapter | Live data is unavailable; adapter contract and provenance validation should precede any real connector. |
| P2 | No ingestion validation/quarantine | Required before accepting external catalogs or element sets. |
| P2 | No event lifecycle/history | No acknowledgement, state transitions, or immutable event history. |
| P2 | No authentication or authorization | Acceptable only for the documented local-only prototype; required before multi-user exposure. |
| P2 | No rate limiting | Add at a trusted gateway or a shared backend when deployment topology is chosen. |
| P2 | No operational audit trail | Add actor/action audit events with identity and persistence when authentication/persistence exist. |
| P2 | No load/performance baseline | Establish benchmarks before query/index or caching decisions. |
| P2 | Dependency vulnerability automation is absent | Add a scheduled dependency audit and review findings before production. |
| P2 | No container runtime smoke test in CI | Docker build alone does not prove startup/readiness; add run-and-probe validation. |
| P2 | No release workflow or signed/tagged release process | Define release artifacts and provenance after branch review. |
| P2 | No backup/restore or retention policy | Needed only when durable operational data is introduced. |

## Constraints and safety boundaries

1. Keep all bundled/sample data explicitly synthetic.
2. Do not relabel a heuristic score as collision probability or a validated risk estimate.
3. Any orbital metric introduced here is a circular, two-body estimate derived from altitude and stated Earth constants. It is not SGP4, covariance propagation, conjunction screening, or flight-safety advice.
4. Do not add a database, login system, external API dependency, paid integration, or deployment target without a justified requirement and threat model.
5. Do not expose this service publicly until authentication, authorization, request controls, TLS, operational monitoring, and domain validation are addressed.
6. Keep changes on a dedicated branch; do not update or merge `main`.
