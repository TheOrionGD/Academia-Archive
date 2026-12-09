# System Architecture — Enticlinx

> **Related Documentation:** [README](Readme.md) · [Tech Stack](TECH_STACK.md) · [Database Schema](DATABASE_SCHEMA.md) · [API Documentation](API_DOCUMENTATION.md)

## 1. Architecture Overview

Enticlinx follows a **decoupled client-server architecture** with a React 18 + TypeScript SPA frontend (`frontend/`) communicating over HTTP/REST and WebSockets with a Python FastAPI backend (`backend/main.py`). The backend integrates a local FAISS vector index for ICD-11 semantic search, an AI/ML extraction pipeline (`services/ai_pipeline.py`, `ML_core/`), and MongoDB for persistence.

```mermaid
flowchart LR
    classDef ui fill:#F8F6F0,stroke:#C0C0C0,stroke-width:2px,color:#414A4C
    classDef core fill:#414A4C,stroke:#D4AF77,stroke-width:2px,color:#F8F6F0

    UI["React 18 + Vite 6 (:4567)"]:::ui -->|HTTP / WebSocket| API["FastAPI Backend (backend/main.py)"]:::core
    API --> MW["Middleware: RequestID, RateLimiter, Validation"]:::core
    MW --> Routes["15 Route Modules (backend/routes/)"]:::core
    Routes --> FAISS["FAISS Index (icd_index.faiss)"]:::core
    Routes --> Mongo["MongoDB (database/mongodb.py)"]:::core
    API --> Prom["Prometheus Metrics (/metrics)"]:::ui
```

## 2. Frontend Architecture (`frontend/src/`)

- **Entry & Routing:** `main.tsx` mounts `App.tsx` with `react-router-dom` (`router/`).
- **State & Networking:** `store/` (Zustand) and `api/` (Axios) manage client state and API calls.
- **UI & Visualization:** `pages/`, `views/`, and `components/` render TanStack Tables and Recharts dashboards.

## 3. Backend Architecture (`backend/`)

- **Lifecycle (`main.py`):** `lifespan` validates environment variables (`core/env.py`), defers MongoDB connection until first CRUD operation, skips Redis (using in-memory rate limiting), and initializes `services/ai_pipeline.py`.
- **Middleware (`middleware/`):** `RequestIDMiddleware`, `RateLimiterMiddleware`, `validation_middleware`, `auth_middleware`, and `global_exception_handler`.
- **Routes (`routes/`):** Modular routers for `admin`, `analytics`, `audit`, `auth`, `chat`, `dashboard`, `extraction`, `health`, `icd`, `jobs`, `notes`, `settings`, `upload`, `ws`.

## 4. Known Architectural Limitations

- In-memory rate limiting (`middleware/rate_limiter.py`) is per-process and not shared across multiple backend workers.
- Deferred MongoDB connection means database connectivity errors surface on the first database request rather than at boot.
