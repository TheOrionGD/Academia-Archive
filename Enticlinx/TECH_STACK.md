# Technology Stack — Enticlinx

> **Related Documentation:** [README](Readme.md) · [Architecture](ARCHITECTURE.md) · [Database Schema](DATABASE_SCHEMA.md)

## 1. Programming Languages

- **Python** (Backend API, ML pipeline, FAISS vector search, tests)
- **TypeScript** (`~5.8.2`, Frontend SPA, state management, E2E/unit tests)

## 2. Frontend Frameworks and Libraries (`frontend/package.json` v6.4.7)

| Category | Technology | Version | Purpose |
|---|---|---|---|
| UI Framework | React & React DOM | `^18.2.0` | Component-based SPA |
| Build Tool | Vite | `^6.2.0` | Dev server (`:4567`) and bundler |
| Styling | Tailwind CSS (`@tailwindcss/vite`) | `^4.1.14` | Utility-first styling |
| Routing | React Router DOM | `^7.13.1` | Client-side navigation |
| State | Zustand | `^5.0.11` | Global client state |
| Data Tables | TanStack React Table | `^8.21.3` | Structured clinical/audit tables |
| Charts | Recharts | `^3.8.0` | Analytics visualizations |
| HTTP Client | Axios | `^1.13.6` | REST API communication |
| Auth / AI SDK | Firebase / `@google/genai` | `^12.10.0` / `^1.29.0` | Auth & Gemini AI integration |
| Testing | Vitest / Playwright | `^4.1.0` / `^1.58.2` | Unit & E2E testing |

## 3. Backend Frameworks and Runtime (`backend/`)

- **FastAPI:** Async REST & WebSocket API (`backend/main.py`).
- **FAISS & NumPy:** Local vector similarity search (`backend/icd_index.faiss`, `backend/icd_embeddings.npy`, `backend/icd11_codes.csv`).
- **Structlog:** Structured JSON/console logging (`backend/utils/logger.py`).
- **Pytest:** Async test runner configured in `backend/pyproject.toml` and `pytest.ini`.

## 4. Database & Monitoring

- **MongoDB:** Primary document database (`backend/database/mongodb.py`, `indexes.py`).
- **Prometheus:** Metrics scraping configured in `monitoring/prometheus.yml` (`/metrics` endpoint).

## 5. Configured vs. Operationally Verified Integrations

- **Verified in Codebase:** FastAPI, FAISS, MongoDB, React/Vite, Firebase SDK, `@google/genai`, Prometheus `/metrics`.
- **Optional / Environment-Dependent (`.env.example`):** External ML service (`VITE_ML_SERVICE_URL`), AWS S3 backups, Sentry, New Relic, Celery Flower (`localhost:5555` in `monitoring/prometheus.yml`).
