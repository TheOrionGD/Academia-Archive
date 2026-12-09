# Development Task Tracking — Anomkorx

> **Related Documentation:** [README](README.md) · [PRD](PRD.md) · [Acceptance Criteria](ACCEPTANCE_CRITERIA.md)

---

## 1. Completed Tasks

- [x] FastAPI application entrypoint and router mounting (`back-end/api/main.py`).
- [x] JWT authentication and `allow_analyst` RBAC guards (`back-end/api/auth.py`, `auth_guards.py`).
- [x] `IsolationForest` ML inference endpoints (`/infer`, `/infer/batch`, `/model/status`).
- [x] Alert ingestion, timeline, top IPs, and incident routes (`alerts.py`, `analysis.py`, `incidents.py`).
- [x] WebSocket live telemetry (`/ws/analyze`, `/stats`, `/suspicious-ips`, `/anomalous-ips`).
- [x] PostgreSQL schema (`init.sql`) and MongoDB async connection (`database.py`).
- [x] React 19 + Vite + Tailwind CSS SOC dashboard (`front-end/src/`).
- [x] Docker Compose multi-service orchestration (`docker-compose.yml`).
- [x] Project renamed and consolidated to **Anomkorx** (commit `8de15c6`) with Apache-2.0 `LICENSE` (commit `bfefea8`).

---

## 2. In-Progress / Partially Implemented Tasks

- [ ] Comprehensive automated unit and integration test suite across all `back-end/core/` workers.
- [ ] Automated CI/CD pipeline (`.github/workflows` was removed in commit `edcb089`).

---

## 3. Pending Tasks & Technical Debt

| Priority | Task | Category |
|---|---|---|
| High | Replace default fallback secrets in `docker-compose.yml` for production deployments | Security |
| Medium | Add automated frontend E2E tests (e.g., Playwright/Vitest) | Testing |
| Medium | Automate `IsolationForest` retraining via `core/feedback_loop.py` | ML Pipeline |
| Low | Capture and add live UI screenshots to `assets/documentation/screenshots/` | Documentation |

---

## 4. Verification Evidence

- RBAC verification scripts: `back-end/test_rbac.py`, `back-end/verify_rbac.py`.
- API & E2E scripts: `back-end/api/test_api.py`, `scripts/e2e_test.py`, `scratch/verify_endpoints.py`.
