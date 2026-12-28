# ORBIT Delivery Plan

## Purpose

Deliver a local-first orbital conjunction exploration and intelligence prototype. Maintain a strict boundary between synthetic demonstration output and authoritative operational space-safety data.

## Completed implementation milestones

- [x] Source-reviewed repository assessment and prioritized development roadmap.
- [x] Corrected Ruff import-order failure in the root launcher.
- [x] Enabled feature-branch CI execution.
- [x] Added streamed request-body byte limits, request IDs, response security headers, and request completion logs.
- [x] Added liveness and readiness API responses.
- [x] Added conjunction filters for risk, identifier, object, and data quality.
- [x] Added object detail and circular two-body orbital estimates.
- [x] Added backend analytics and explicit catalog provenance.
- [x] Integrated analytics and orbital metric estimates into the browser UI.
- [x] Added tests for middleware, API extensions, analytics, and orbital estimates.
- [x] Added coverage report generation and a container readiness smoke test to CI.
- [x] Added API and orbital metric documentation.

## Remote validation still required

- [ ] Confirm the current draft pull request's Python 3.11/3.12/3.13 CI results.
- [ ] Confirm the new streamed-body middleware tests pass on GitHub Actions.
- [ ] Confirm test coverage artifact generation.
- [ ] Confirm the container starts and answers the readiness endpoint.
- [ ] Review any remote CI failure and commit the correction separately.
- [ ] Fresh-clone verification from GitHub.
- [ ] Hosted deployment, release tag, and backup/recovery only after platform access, identity controls, data governance, and operational requirements exist.

## Decisions and constraints

- No external tracking API, paid service, database, login system, or live data source is invented.
- Demonstration data is explicitly marked synthetic and generated locally at process startup.
- Score is a heuristic index, not a probability of collision or an operational alert threshold.
- Orbital metrics are circular two-body estimates based on altitude alone, not propagation or flight-safety products.
- No repository visibility, license, existing main-branch work, or user data are changed.
- Changes stay on a separate development branch and remain unmerged pending review.
