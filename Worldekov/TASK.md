# Development Task Tracking — Worldekov Ecosphere

This is a repository-state backlog, not a record of work performed by a project team. Statuses below describe evidence inspected in the current worktree.

## Status definitions

- **Implemented:** Relevant source/configuration is present; this does not imply runtime verification.
- **Partially implemented:** Some layers or paths exist, but required behavior is incomplete.
- **Unverified:** No reliable test/deployment evidence establishes behavior.
- **Pending:** Recommended work not evidenced as completed.
- **Blocked:** Cannot be completed safely until a dependency is resolved.

## Implemented code areas

| Area | Evidence | Verification |
|---|---|---|
| Next.js client and persona routes | `WorldekovCLIENT/app/`, `components/`, `lib/` | Source present; build/test not run |
| Spring API gateway | Controllers, services, repositories, `pom.xml`, Dockerfile | Source present; tests not found |
| FastAPI service | `WorldekovServices/ml-gateway/app/` | Source present; tests not found |
| MongoDB access | Node driver and Spring Data repositories | Implemented in selected paths; schema/migrations incomplete |
| Desktop/mobile configuration | Electron source, Capacitor config, Android project | Configured; packaging unverified |
| Repository docs | Files listed in the repository documentation map | Content reviewed and linked; implementation remains authoritative |

## Priority backlog

| ID | Priority | Status | Task | Dependencies | Evidence / verification |
|---|---|---|---|---|---|
| SEC-01 | P0 / Critical | Pending | Replace demo login with a verified identity flow; enforce password/OTP verification and server-side authorization. | None | `AuthContext.tsx`, Next auth routes, and Spring `AuthService` currently allow login without password verification. Add negative and role-escalation tests. |
| SEC-02 | P0 / Critical | Pending | Remove insecure source defaults, rotate any exposed credentials, and configure secrets only through deployment secret management. | None | Configuration classes contain fallback values; do not copy them into documentation or deployments. |
| SEC-03 | P0 / Critical | Pending | Enforce tenant and role authorization on every protected API and Next.js API handler. | SEC-01 | Middleware excludes `/api`; Spring route role checks are selective. Add per-route authorization tests. |
| DATA-01 | P1 / High | Pending | Define a canonical MongoDB schema, indexes, migration strategy, and ownership/retention rules. | SEC-03 | 53 Java `@Document` entities plus extra Next.js collection names; no migration system found. |
| DATA-02 | P1 / High | Pending | Make seed operations explicit, environment-restricted, and non-destructive by default. | DATA-01 | `POST` and `GET /api/db/seed` reset collections unless `reset` is false. |
| REL-01 | P1 / High | Pending | Reconcile Python imports with locked and declared dependencies. | None | `pandas` and `numpy` are imported but not directly declared. Verify clean install from manifests. |
| REL-02 | P1 / High | Pending | Make unavailable-service and fallback behavior explicit; remove synthetic success-shaped results where inappropriate. | None | OCR, telemetry, and API clients include fallback or simulated behavior. Add tests for source/status semantics. |
| TEST-01 | P1 / High | Pending | Add client, Java, and Python unit/integration tests for critical flows. | SEC-01, DATA-01 | Test dependencies exist, but no test files were found. |
| API-01 | P2 / Medium | Pending | Add contract tests and keep API documentation generated or checked against route definitions. | TEST-01 | Multiple independent API surfaces exist across Next.js, Spring, and FastAPI. |
| OPS-01 | P2 / Medium | Blocked | Repair CI/deployment for the active client and add reproducible service deployment checks. | REL-01, TEST-01 | Pages workflow targets missing `WorldekovReactClient/`; no active-client CI found. |
| UX-01 | P2 / Medium | Pending | Run accessibility and responsive audits across public and role-specific pages. | None | Contrast script exists; no complete audit evidence. |
| DATA-03 | P3 / Low | Pending | Add provenance and validation for energy/carbon calculations and analytical outputs. | DATA-01, TEST-01 | Current data and model outputs are not independently validated. |

## Known defects and technical debt

- Authentication does not verify passwords in the primary client login path.
- Spring login creates/retrieves users without password verification; OTP implementation requires a security review.
- Some configurations rely on insecure defaults; rotate/remove them before deployment.
- The `WorldekovReactClient/` directory is missing in the current worktree while its Pages workflow still references it.
- Python manifests do not directly declare `pandas` and `numpy`, though service code imports them.
- Some domain classes are stubs with only `id`/`name` fields, and some service endpoints return empty/static/in-memory values.
- No migration tool or complete test suite was found.
- The client database seed route is destructive by default.

## Suggested next actions

1. Resolve SEC-01 through SEC-03 before exposing the app or using real data.
2. Resolve REL-01 and DATA-01; then add TEST-01 and DATA-02 protections.
3. Verify service contracts and API documentation with tests.
4. Repair CI for the active Next.js client and decide whether the missing Vite client should be restored or removed from workflow references.
5. Conduct accessibility, provenance, deployment, and operational reviews.

See [SECURITY.md](SECURITY.md), [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md), [API_DOCUMENTATION.md](API_DOCUMENTATION.md), and [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md).
