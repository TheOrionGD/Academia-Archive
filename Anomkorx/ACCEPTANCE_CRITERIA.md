# Feature Acceptance Criteria — Anomkorx

> **Related Documentation:** [README](README.md) · [PRD](PRD.md) · [API Documentation](API_DOCUMENTATION.md) · [Task Tracking](TASK.md)

---

## 1. Authentication & RBAC (`FR-01`)

- **Precondition:** User exists in database (e.g., via `POST /users/` or `seed_users.py`).
- **Positive Test:** `POST /token` with valid credentials returns HTTP 200 and a JWT `access_token`.
- **Negative Test:** `GET /anomalies` without a token or with a non-analyst token returns HTTP `401` or `403`.
- **Verification Status:** Verified via `back-end/test_rbac.py` and `back-end/verify_rbac.py`.

---

## 2. ML Anomaly Inference (`FR-02`)

- **Precondition:** `models/isolation_forest.joblib` and `models/scaler.joblib` are loaded; user is authenticated as an analyst.
- **Positive Test:** `POST /infer` with valid feature vector returns HTTP 200 with prediction (`1` or `-1`) and anomaly score.
- **Negative Test:** Unauthenticated request returns HTTP `401`.
- **Verification Status:** Implemented in `back-end/api/routes/anomalies.py` and `back-end/core/realtime_ml.py`.

---

## 3. Alert & Incident Management (`FR-03`)

- **Precondition:** FastAPI server and databases (PostgreSQL/MongoDB) are running.
- **Positive Test:** `POST /ingest` stores event; `GET /timeline`, `GET /ips/top`, and `GET /incidents` return HTTP 200.
- **Verification Status:** Implemented in `back-end/api/routes/alerts.py` and `incidents.py`.

---

## 4. WebSocket Live Telemetry (`FR-04`)

- **Precondition:** Backend is running and accepting WebSocket connections.
- **Positive Test:** Connecting to `WS /ws/analyze` establishes a live stream; `GET /stats` returns HTTP 200.
- **Verification Status:** Implemented in `back-end/api/routes/websocket.py` and `front-end/src/hooks/useSocket.js`.

---

## 5. SOC Dashboard (`FR-05`)

- **Precondition:** Frontend built or running via `npm run dev` (`front-end/`).
- **Positive Test:** `npm run build` succeeds; `Dashboard.jsx`, `AlertsPage.jsx`, and `IncidentsPage.jsx` render without runtime errors.
- **Verification Status:** Implemented in `front-end/src/`.
