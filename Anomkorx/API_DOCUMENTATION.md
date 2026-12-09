# API Documentation — Anomkorx

> **Related Documentation:** [README](README.md) · [Architecture](ARCHITECTURE.md) · [Database Schema](DATABASE_SCHEMA.md) · [Acceptance Criteria](ACCEPTANCE_CRITERIA.md)

---

## 1. API Overview and Base URLs

- **Framework:** FastAPI (`back-end/api/main.py`)
- **Default Local Base URL:** `http://localhost:8000`
- **Interactive Docs:** `http://localhost:8000/docs` (Swagger UI) and `http://localhost:8000/redoc`

---

## 2. Authentication & Authorization

- **Scheme:** OAuth2 / JWT Bearer Token (`Authorization: Bearer <token>`).
- **Token Endpoint:** `POST /token`
- **RBAC Guard:** `allow_analyst` (`back-end/api/auth_guards.py`) restricts sensitive ML and incident endpoints to authenticated analysts.

---

## 3. Verified FastAPI Routes (`back-end/api/routes/`)

| Method | Path | Source | Auth / Guard | Purpose |
|---|---|---|---|---|
| `GET` | `/health` | `health.py` | Public | Service health status |
| `POST` | `/token` | `auth.py` | Public | Issue JWT access token |
| `GET` | `/users/me` | `auth.py` | Authenticated | Current authenticated user |
| `POST` | `/users/` | `auth.py` | Public | Register new user |
| `GET` | `/` (alerts router) | `alerts.py` | — | List alerts |
| `GET` | `/timeline` | `alerts.py` | — | Alert timeline aggregation |
| `GET` | `/ips/top` | `alerts.py` | — | Top suspicious IPs |
| `POST` | `/ingest` | `alerts.py` | — | Ingest single security alert |
| `POST` | `/ingest/batch` | `alerts.py` | — | Batch ingest security alerts |
| `POST` | `/analyze` | `analysis.py` | — | Analyze single event |
| `POST` | `/analyze-batch` | `analysis.py` | — | Batch analyze events |
| `GET` | `/anomalies` | `anomalies.py` | `allow_analyst` | List anomalies |
| `POST` | `/infer` | `anomalies.py` | `allow_analyst` | Run ML inference |
| `POST` | `/infer/batch` | `anomalies.py` | `allow_analyst` | Batch ML inference |
| `GET` | `/model/status` | `anomalies.py` | `allow_analyst` | ML model status |
| `GET` | `/incidents` | `incidents.py` | `allow_analyst` | List incidents |
| `WS` | `/ws/analyze` | `websocket.py` | — | Real-time WebSocket analysis |
| `GET` | `/stats`, `/suspicious-ips`, `/anomalous-ips` | `websocket.py` | — | Live telemetry stats |

---

## 4. Example Requests

### Health Check
```bash
curl http://localhost:8000/health
```

### Obtain JWT Token
```bash
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=analyst&password=your_password"
```
