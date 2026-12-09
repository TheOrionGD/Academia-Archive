# API Reference — Enticlinx

> **Related Documentation:** [README](Readme.md) · [Architecture](ARCHITECTURE.md) · [Database Schema](DATABASE_SCHEMA.md) · [Security](SECURITY.md)

## 1. API Overview

- **Framework:** FastAPI (`backend/main.py`)
- **Default Port:** `8000` (configured in `.env.example` and `monitoring/prometheus.yml`)
- **Authentication:** JWT / Session tokens (`core/session_auth.py`) and Firebase Admin SDK (`routes/auth.py`).
- **Rate Limiting:** In-memory `RateLimiterMiddleware` (`RATE_LIMIT_RPM=60` default in `.env.example`).

## 2. Route Modules (`backend/routes/`)

| Module | File | Responsibility |
|---|---|---|
| **Health & Metrics** | `routes/health.py`, `main.py` | Health checks and Prometheus `/metrics` endpoint |
| **Authentication** | `routes/auth.py` | User login, session validation, token handling |
| **Clinical Notes** | `routes/notes.py` | Note submission, retrieval, approval, rejection |
| **Extraction** | `routes/extraction.py` | Clinical entity extraction endpoints |
| **ICD-11 Search** | `routes/icd.py` | Semantic ICD-11 code lookup via FAISS |
| **Jobs** | `routes/jobs.py` | Background job status and tracking |
| **Upload** | `routes/upload.py` | File upload handling (`MAX_FILE_SIZE_MB=100` in `.env.example`) |
| **Chat** | `routes/chat.py` | Clinical AI chat endpoints |
| **Dashboard & Analytics** | `routes/dashboard.py`, `routes/analytics.py` | Aggregated clinical and operational metrics |
| **Audit** | `routes/audit.py` | Audit log retrieval and review |
| **Admin & Settings** | `routes/admin.py`, `routes/settings.py` | User/role administration and system settings |
| **WebSockets** | `routes/ws.py` | Real-time job and notification streaming |

## 3. Error Handling & Validation

- **Request Validation:** Enforced by `middleware/validation_middleware.py` and Pydantic models (`backend/models/`).
- **Error Format:** Handled globally by `middleware/error_handler.py` (`global_exception_handler`) for `EnticlinxException` and unexpected server errors, with `RequestIDMiddleware` attaching trace IDs.
