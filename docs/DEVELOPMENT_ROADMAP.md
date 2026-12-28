# ORBIT Development Roadmap

This roadmap is derived from the source-reviewed repository assessment dated 2026-12-28. It prioritizes useful engineering that fits the current local-first synthetic-data prototype.

## Immediate implementation scope

### Milestone A — CI and quality baseline
- Repair the confirmed Ruff import-order failure.
- Add a coverage measurement and report to CI.
- Add a container startup/readiness smoke test after image build.
- Keep the existing Python version matrix and separate Docker job.

### Milestone B — API hardening and observability
- Count streamed ASGI request bytes, not only the declared Content-Length.
- Return 400 for malformed length headers and 413 when the byte budget is exceeded.
- Validate or replace inbound request IDs and return the chosen ID in the response.
- Emit structured request completion logs without request bodies or sensitive values.
- Add a readiness endpoint separate from liveness.

### Milestone C — catalog intelligence
- Add conjunction filtering by object identifier and data quality.
- Add an object detail route.
- Add explicitly qualified circular-orbit estimate metrics with constants, equations, units, and limitations.
- Add tested backend aggregations for risk bands, data-quality bands, and object types.
- Add a catalog provenance endpoint.

### Milestone D — validation and documentation
- Add unit and API tests for every new contract.
- Add security-focused tests for body size and request-ID behavior.
- Add orbital-methodology and API reference documentation.
- Update README and changelog only after implementation is reflected in the code.

## Backlog by engineering domain

| # | Domain | Opportunity | Priority |
|---:|---|---|---|
| 1 | Architecture | Separate ASGI middleware from route assembly | P1 |
| 2 | Backend | Enforce streamed request-size limits | P0 |
| 3 | Backend | Add correlation/request IDs | P1 |
| 4 | Observability | Structured request completion logs | P1 |
| 5 | API | Add readiness alongside liveness | P1 |
| 6 | API | Add object identifier conjunction filter | P1 |
| 7 | API | Add data-quality conjunction filter | P1 |
| 8 | API | Add object detail endpoint | P1 |
| 9 | Domain | Add circular two-body orbital metric estimates | P1 |
| 10 | Analytics | Add reusable risk-band aggregation | P1 |
| 11 | Analytics | Add data-quality and object-type distributions | P1 |
| 12 | Data governance | Expose synthetic catalog provenance | P1 |
| 13 | QA | Add middleware and security regression tests | P1 |
| 14 | QA | Add analytics and orbital calculation tests | P1 |
| 15 | QA | Measure and publish test coverage | P1 |
| 16 | DevOps | Add container runtime health smoke test | P1 |
| 17 | Security | Add scheduled dependency vulnerability review | P2 |
| 18 | Data | Define external catalog adapter contract | P2 |
| 19 | Data | Add schema validation and quarantine for external feeds | P2 |
| 20 | Persistence | Define event history and retention model | P2 |
| 21 | Application | Add event lifecycle and acknowledgement workflow | P2 |
| 22 | Security | Add authentication and role-based authorization for multi-user deployment | P2 |
| 23 | Security | Add shared rate limiting at gateway/service boundary | P2 |
| 24 | Governance | Add durable actor/action audit trail after identity and persistence exist | P2 |
| 25 | Performance | Establish repeatable API and catalog load benchmarks | P2 |
| 26 | Reliability | Add backup/restore and recovery runbooks if persistence is adopted | P2 |
| 27 | DevOps | Add release workflow, artifact provenance, and signed tags | P2 |
| 28 | Analytics | Add historical trend analysis after real sourced records exist | P2 |

## Acceptance principles

- Preserve current API behavior unless a new optional query parameter or additive endpoint is introduced.
- Never silently change the score formula or display bands.
- All new derived values must name their assumptions and units.
- New behavior must have tests and documentation.
- CI must be green on the supported Python matrix and the container must start and answer readiness checks.
- Branch changes remain reviewable and are not merged automatically.
