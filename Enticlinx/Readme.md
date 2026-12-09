<table align="center" width="100%">
  <tr>
    <td align="center" style="border: 2px solid #C9A227; padding: 28px; background-color: #414A4C;">
      <h1 align="center"><strong>Enticlinx</strong></h1>
      <p align="center">
        <em>Clinical AI Platform for NLP Entity Extraction, ICD-11 Semantic Search, and Role-Based Clinical Workflows</em>
      </p>
    </td>
  </tr>
</table>

---

<p align="center">
  <img src="logo.png" alt="Enticlinx â€” Project Logo" width="240" />
</p>

<p align="center">
  [![License](https://img.shields.io/badge/License-MIT-C9A227?style=flat-square)](LICENSE)
  [![Status](https://img.shields.io/badge/Status-Active%20Development-C0C0C0?style=flat-square)]()
  [![Technology](https://img.shields.io/badge/Built%20With-Python%20%7C%20FastAPI%20%7C%20React%2018%20%7C%20FAISS%20%7C%20MongoDB-D4AF77?style=flat-square)]()
</p>

<p align="center">
  <strong>Full-stack clinical data and AI workspace combining a Python/FastAPI backend, FAISS vector search over ICD-11 codes, MongoDB persistence, and a React 18 + TypeScript + Vite 6 frontend.</strong>
</p>

---

## 1. Project Title and Tagline

### Enticlinx

Enticlinx (`v6.4.7` in `frontend/package.json`) is a full-stack clinical AI and data platform designed to process clinical notes, extract medical entities, map conditions to standardized ICD-11 codes using local FAISS vector similarity search, and manage multi-role clinical review workflows. It pairs a Python FastAPI backend (`backend/main.py`) with a React 18 + TypeScript + Tailwind CSS 4 frontend (`frontend/`).

**Tagline:** Clinical ICD-11 Semantic Search, Role-Based Data Platform & AI Workspace

| Project information | Details |
|---|---|
| Project name | Enticlinx |
| Project category | Full-Stack Web Application / Clinical AI & Data Platform |
| Primary domain | Healthcare Informatics & Clinical NLP |
| Development status | Active Development (v6.4.7) |
| Primary language | Python (Backend) & TypeScript (Frontend) |
| Main framework | FastAPI (Backend) & React 18 + Vite 6 (Frontend) |
| Repository | https://github.com/TheOrionGD/Enticlinx |
| License | MIT License |

### Project identity

Enticlinx distinguishes itself from generic CRUD dashboards by integrating a pre-built local FAISS vector index (`backend/icd_index.faiss`) and pre-computed embeddings (`backend/icd_embeddings.npy`) over `backend/icd11_codes.csv` directly into a role-based clinical workflow. Rather than relying solely on external APIs for code lookup, it performs local semantic similarity search alongside AI-assisted clinical entity extraction and strict role-based access control (`admin`, `doctor`, `nurse`, `auditor`, `coder`, `staff`, `patient`).

The platform is built for clinical teams, medical coders, auditors, and healthcare data administrators who need structured note ingestion, automated entity extraction, ICD-11 code validation, and auditable review pipelines.

### Project objectives

1. **Semantic ICD-11 Lookup:** Provide fast, local vector similarity search over ICD-11 medical codes using FAISS and NumPy embeddings.
2. **Clinical Entity Extraction & Note Processing:** Ingest clinical notes, extract structured medical entities, and support asynchronous job processing.
3. **Role-Based Clinical Governance:** Enforce granular permissions across 7 clinical and administrative roles (`admin`, `doctor`, `nurse`, `auditor`, `coder`, `staff`, `patient`).
4. **Real-Time & Auditable Workspace:** Deliver a responsive React 18 + TypeScript interface with WebSocket updates, analytics dashboards, and structured audit trails.

---

## 2. Visual Showcase

### Primary application preview

![Primary application preview](logo.png)

*Figure 1: Official Enticlinx brand mark (`logo.png`) located at the repository root (also mirrored in `frontend/public/logo.png` and `backend/static/logo_source.png`).*

### Additional visual references

| Preview | Description |
|---|---|
| ![Enticlinx Logo](logo.png) | Primary Enticlinx logo (`logo.png`) |
| ![Frontend Logo](frontend/public/logo.png) | Frontend public asset (`frontend/public/logo.png`) |
| ![Backend Logo Source](backend/static/logo_source.png) | Backend static logo source (`backend/static/logo_source.png`) |

### Architecture preview

```mermaid
flowchart LR
    UI["React 18 + Vite 6 (:4567)"] -->|HTTP / WebSocket| API["FastAPI Backend (backend/main.py)"]
    API --> FAISS["FAISS Index (icd_index.faiss)"]
    API --> Mongo["MongoDB (database/mongodb.py)"]
    API --> Prom["Prometheus Metrics (/metrics)"]
```

*Figure 2: High-level system architecture connecting the React/Vite frontend, FastAPI backend, FAISS vector index, MongoDB persistence, and Prometheus metrics.*

### Visual asset information

- Main interface: React 18 + TypeScript single-page application served via Vite 6 on port `4567`.
- Navigation: Client-side routing via `react-router-dom` (`frontend/src/router/`) with role-aware views (`frontend/src/pages/`, `frontend/src/views/`).
- Primary workflow: Clinical note submission, AI entity extraction, ICD-11 semantic mapping, and multi-role review/approval.
- Responsive behavior: Built with Tailwind CSS 4 (`@tailwindcss/vite`) for adaptive desktop and mobile layouts.
- Design characteristics: Data-dense clinical workspace utilizing `@tanstack/react-table` for structured tables, `recharts` for analytics visualizations, `lucide-react` for iconography, and `motion` for UI transitions.

---

## 3. About the Project

### Project overview

Enticlinx is a clinical AI and data platform engineered to bridge unstructured clinical documentation and standardized medical coding. The repository contains a complete backend service (`backend/`), a modern TypeScript frontend (`frontend/`), Prometheus monitoring configuration (`monitoring/prometheus.yml`), and Windows startup automation (`start_system.bat`).

### Problem statement

Clinical documentation often contains unstructured free-text notes that require manual review to extract diagnoses, procedures, and corresponding ICD-11 codes. Manual coding is time-consuming, prone to inconsistency, and difficult to audit across multiple clinical roles (nurses, doctors, coders, and auditors).

### Proposed solution

Enticlinx automates the initial extraction and coding pipeline while keeping human experts in the loop:
- **Ingestion & Extraction:** Notes and uploaded files are processed through `backend/routes/notes.py`, `backend/routes/upload.py`, and `backend/routes/extraction.py` using `backend/services/ai_pipeline.py` and `backend/ML_core/`.
- **Semantic ICD-11 Mapping:** `backend/routes/icd.py` queries the local FAISS index (`icd_index.faiss`) and NumPy embeddings (`icd_embeddings.npy`) against `icd11_codes.csv` to surface relevant ICD-11 codes.
- **Role-Based Review:** `backend/core/roles.py` defines distinct permissions for `admin`, `doctor`, `nurse`, `auditor`, `coder`, `staff`, and `patient`, ensuring each actor only performs authorized actions.

### Target audience

| Audience | Requirement | Relevant functionality |
|---|---|---|
| Doctors & Nurses | Fast clinical note submission, entity review, and approval | `notes`, `extraction`, `chat`, `icd` routes and clinical views |
| Medical Coders & Auditors | Accurate ICD-11 code lookup, validation, and audit trails | `icd`, `audit`, `analytics` routes and TanStack Table views |
| System Administrators | User management, role administration, and system health monitoring | `admin`, `settings`, `health`, `/metrics` endpoints |

### Project scope

**Included in the current implementation**

- FastAPI backend with modular routers (`admin`, `analytics`, `audit`, `auth`, `chat`, `dashboard`, `extraction`, `health`, `icd`, `jobs`, `notes`, `settings`, `upload`, `ws`).
- Local FAISS vector index (`icd_index.faiss`) and embeddings (`icd_embeddings.npy`) for ICD-11 code search.
- MongoDB integration with deferred connection initialization and index management (`backend/database/`).
- React 18 + TypeScript + Vite 6 frontend with Zustand state management, Recharts, TanStack Table, Firebase SDK, and `@google/genai`.
- Comprehensive backend `pytest` suite and frontend `vitest` + `playwright` test configurations.

**Partially implemented / Environment-dependent**

- External ML service integration (`VITE_ML_SERVICE_URL`), AWS S3 backups, Sentry, and New Relic monitoring are configured as optional environment variables in `.env.example`.
- Prometheus scraping (`monitoring/prometheus.yml`) targets `localhost:8000` (API) and `localhost:5555` (Celery Flower if enabled).

**Outside the current implementation**

- Native mobile applications (iOS/Android).
- Redis-backed distributed caching (explicitly removed in `backend/main.py` in favor of in-memory rate limiting).

### Current implementation status

The core applicationâ€”covering FastAPI routes, middleware, RBAC roles, FAISS ICD-11 search, MongoDB persistence, and the React/TypeScript frontendâ€”is implemented and structured for both local development (`start_system.bat`) and production deployment (`setup_production.sh`).

---

## 4. Why This Project Matters

### Practical problem

Healthcare organizations face high administrative overhead when translating clinical narratives into standardized ICD-11 classifications while maintaining strict access controls and auditability.

### Existing challenges

1. **Unstructured Clinical Text:** Free-text notes require specialized NLP pipelines to extract actionable medical entities.
2. **ICD-11 Complexity:** Searching large medical taxonomies by exact keyword often misses semantically related conditions.
3. **Compliance & Access Control:** Clinical platforms must strictly separate permissions between data entry, clinical approval, coding, and auditing.

### Project approach

Enticlinx combines local vector search (FAISS) with AI-assisted extraction and a centralized RBAC permission matrix (`backend/core/roles.py`). By deferring MongoDB connection until the first database operation (`backend/main.py`), the API avoids startup timeouts and degrades gracefully if infrastructure is temporarily unavailable.

### Expected benefits

| Area | Expected benefit | Implementation evidence |
|---|---|---|
| Semantic Search | Sub-second local ICD-11 similarity lookup | `backend/icd_index.faiss`, `backend/icd_embeddings.npy` |
| Security & Governance | Granular 7-role RBAC and request validation | `backend/core/roles.py`, `backend/middleware/` |
| Observability | Structured logging and Prometheus metrics | `structlog`, `backend/utils/metrics.py`, `monitoring/prometheus.yml` |

### Limitations and practical considerations

- Requires valid MongoDB, Firebase, and Gemini API credentials in `.env` for full functionality.
- In-memory rate limiting (`middleware/rate_limiter.py`) is scoped per-process rather than distributed across multiple worker instances.

---

## 5. Key Features

### Feature 01 â€” Semantic ICD-11 Vector Search

**Purpose:** Enable fast, meaning-based lookup of ICD-11 medical codes from clinical terms or extracted entities.

**Description:** Uses pre-computed embeddings (`icd_embeddings.npy`) indexed with FAISS (`icd_index.faiss`) alongside `icd11_codes.csv` to return semantically similar ICD-11 codes.

**How it works:**
1. User or extraction pipeline submits a clinical query to `backend/routes/icd.py`.
2. The query is embedded and searched against `icd_index.faiss`.
3. Matching ICD-11 codes and metadata from `icd11_codes.csv` are returned.

**Technical implementation:** Python, FAISS, NumPy, `backend/routes/icd.py`.

**User benefit:** Eliminates brittle exact-match keyword searching when coding clinical conditions.

**Implementation status:** IMPLEMENTED_AND_VERIFIED

### Feature 02 â€” Role-Based Access Control (RBAC) & Auth

**Purpose:** Enforce strict separation of duties across clinical, coding, auditing, and administrative users.

**Description:** Implements a 7-role permission matrix (`admin`, `doctor`, `nurse`, `auditor`, `coder`, `staff`, `patient`) with JWT/session authentication and middleware enforcement.

**How it works:**
1. Users authenticate via `backend/routes/auth.py` (with Firebase/JWT support).
2. `backend/core/roles.py` maps each role to explicit permissions (e.g., `notes.approve`, `audit.view_all`, `icd.validate`).
3. Middleware and route dependencies validate permissions on every request.

**Technical implementation:** `backend/core/roles.py`, `backend/core/session_auth.py`, `backend/middleware/auth_middleware.py`.

**User benefit:** Protects sensitive clinical workflows and ensures auditable accountability.

**Implementation status:** IMPLEMENTED_AND_VERIFIED

### Feature 03 â€” Clinical Note Ingestion & AI Extraction

**Purpose:** Process clinical notes and uploaded documents to extract structured medical entities.

**Description:** Supports note submission, file uploads, background job tracking, and AI-driven entity extraction.

**How it works:**
1. Notes or files are submitted via `routes/notes.py` or `routes/upload.py`.
2. `services/ai_pipeline.py` and `routes/extraction.py` process the text.
3. Results and job statuses are tracked via `routes/jobs.py` and pushed in real time over `routes/ws.py`.

**Technical implementation:** FastAPI, `services/ai_pipeline.py`, `ML_core/`, WebSockets (`routes/ws.py`).

**User benefit:** Automates initial clinical data structuring and reduces manual entry.

**Implementation status:** IMPLEMENTED_AND_VERIFIED

### Feature inventory

| Feature | Module | Status | Verification evidence |
|---|---|---|---|
| ICD-11 Vector Search | `backend/routes/icd.py` | Implemented | `backend/tests/test_icd_mapping.py` |
| RBAC & Auth | `backend/core/roles.py`, `routes/auth.py` | Implemented | `backend/tests/test_roles.py`, `test_auth.py` |
| Extraction Pipeline | `backend/routes/extraction.py` | Implemented | `backend/tests/test_extraction_pipeline.py` |
| Notes & Jobs | `backend/routes/notes.py`, `routes/jobs.py` | Implemented | `backend/tests/test_notes.py`, `test_jobs_flow.py` |
| Audit & Analytics | `backend/routes/audit.py`, `routes/analytics.py` | Implemented | `backend/tests/test_auditor.py` |

### Supporting capabilities

- Real-time WebSocket notifications (`backend/routes/ws.py`)
- Prometheus metrics endpoint (`/metrics`) and `monitoring/prometheus.yml`
- Admin and workflow user seeding scripts (`backend/seed_admin.py`, `backend/seed_workflow_users.py`)
- Automated request ID tracking, global exception handling, and in-memory rate limiting

---

## 6. How It Works

### System execution overview

When `backend/main.py` starts, the FastAPI `lifespan` handler validates environment variables (`core/env.py`), defers MongoDB connection until the first database request, skips Redis (using in-memory rate limiting instead), and initializes the ML pipeline (`services/ai_pipeline.py`). The React frontend (`frontend/src/main.tsx`) connects to the backend via REST (`axios`) and WebSockets.

### Primary execution lifecycle

```mermaid
flowchart TD
    A["FastAPI Lifespan Startup"] --> B["Validate Environment (core/env.py)"]
    B --> C["Initialize ML Pipeline (ai_pipeline.py)"]
    C --> D["Client Request (React :4567)"]
    D --> E["Middleware: RequestID, RateLimiter, Validation"]
    E --> F["Route Handler & RBAC Check (core/roles.py)"]
    F --> G["FAISS Search / MongoDB CRUD / AI Pipeline"]
    G --> H["JSON Response or WebSocket Push"]
```

### Request processing

1. **Input:** HTTP/WebSocket request from the React frontend (`localhost:4567`).
2. **Validation:** `RequestIDMiddleware`, `RateLimiterMiddleware`, and `validation_middleware` inspect the request.
3. **Processing:** FastAPI route handlers execute business logic, ML inference, or FAISS vector queries.
4. **Persistence:** `database/mongodb.py` lazily initializes the MongoDB client and executes async CRUD operations.
5. **Response:** Structured JSON response or real-time WebSocket event.
6. **Error handling:** `global_exception_handler` catches `EnticlinxException` and unhandled errors, logging via `structlog`.

---

## 7. Technology Stack

### Technology overview

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Language (Backend) | Python | 3.x (3.14+ compatible) | API, ML pipeline, FAISS search |
| Language (Frontend) | TypeScript | ~5.8.2 | Type-safe UI development |
| Frontend | React + Vite | 18.2.0 / 6.2.0 | SPA UI and dev/build tooling |
| Styling | Tailwind CSS | 4.1.14 | Utility-first styling |
| Backend | FastAPI | â€” | Async REST & WebSocket API |
| Vector Search | FAISS + NumPy | â€” | Local ICD-11 similarity search |
| Database | MongoDB | â€” | Document persistence |
| Authentication | Firebase + JWT | 12.10.0 (Web SDK) | User authentication & RBAC |
| Testing | Pytest / Vitest / Playwright | 4.1.0 / 1.58.2 (FE) | Unit, integration, and E2E tests |
| Monitoring | Prometheus + structlog | â€” | Metrics (`/metrics`) & structured logs |

### Frontend technologies

- **Core:** React `18.2.0`, React DOM `18.2.0`, React Router DOM `7.13.1`, TypeScript `~5.8.2`, Vite `6.2.0`.
- **UI & Visualization:** Tailwind CSS `4.1.14`, TanStack React Table `8.21.3`, Recharts `3.8.0`, Lucide React `0.546.0`, Motion `12.23.24`.
- **State & Networking:** Zustand `5.0.11`, Axios `1.13.6`, Firebase `12.10.0`, `@google/genai` `1.29.0`.

### Backend technologies

- **API & Middleware:** FastAPI, `structlog`, `RequestIDMiddleware`, `RateLimiterMiddleware`, `validation_middleware`.
- **AI & Search:** FAISS (`icd_index.faiss`), NumPy (`icd_embeddings.npy`), `ML_core/`, `services/ai_pipeline.py`.

---

## 8. Application Preview

### Interface overview

The frontend (`frontend/src/`) is organized into modular `pages/`, `views/`, `components/`, `hooks/`, `store/`, and `api/` directories. It runs on `http://localhost:4567` in development mode.

### Non-visual project preview

- **Backend API:** Exposes REST endpoints under `/api` and WebSocket endpoints via `backend/routes/ws.py`, plus Prometheus metrics at `/metrics`.
- **Frontend Scripts (`frontend/package.json`):**
  - `npm run dev` â€” Starts Vite dev server on port `4567` (`--host=0.0.0.0`)
  - `npm run build` â€” Builds production bundle
  - `npm run lint` â€” Runs `tsc --noEmit`
  - `npm run test:run` â€” Runs Vitest unit tests
  - `npm run test:e2e` â€” Runs Playwright E2E tests

---

## 9. Getting Started

### Prerequisites

| Requirement | Minimum version | Purpose |
|---|---|---|
| Node.js | >= 20 | Frontend runtime |
| npm | >= 10 | Frontend package manager |
| Python | 3.10+ | Backend API and ML pipeline |
| MongoDB | Local or Atlas | Primary database |

### Clone the repository

```bash
git clone https://github.com/TheOrionGD/Enticlinx.git
cd Enticlinx
```

### Install dependencies

**Frontend:**
```bash
cd frontend
npm install
cd ..
```

**Backend:**
Ensure your Python virtual environment is active and backend dependencies are installed.

### Environment configuration

Create a local environment file from `.env.example`:

```bash
cp .env.example .env
```

Configure the required variables (never commit real secrets):

| Variable | Required | Purpose |
|---|---|---|
| `VITE_MONGODB_URI` | Yes | MongoDB Atlas or local connection string |
| `VITE_GEMINI_API_KEY` | Yes | Google Gemini AI API key |
| `VITE_FIREBASE_PROJECT_ID` | Yes | Firebase Admin SDK project ID |
| `VITE_FIREBASE_CLIENT_EMAIL` | Yes | Firebase Admin SDK service account email |
| `VITE_FIREBASE_PRIVATE_KEY` | Yes | Firebase Admin SDK private key |
| `VITE_JWT_SECRET` | Yes | Secret key for JWT token generation |
| `PORT` | No | Backend API port (default `8000` in `.env.example`) |

### Database setup

Seed initial admin and workflow users using the provided scripts:

```bash
python backend/seed_admin.py
python backend/seed_workflow_users.py
```

### Start the development environment

**Windows (all-in-one):**
```bat
.\start_system.bat
```

**Manual:**
- Backend: Run `backend/start_backend.ps1` or start FastAPI via `uvicorn`.
- Frontend:
```bash
cd frontend
npm run dev
```

### Build the application

```bash
cd frontend
npm run build
```

### Run tests

**Backend:**
```bash
pytest
```

**Frontend:**
```bash
cd frontend
npm run test:run
npm run test:e2e
```

---

## 10. How to Use

### Initial access

1. Start the backend and frontend servers.
2. Open `http://localhost:4567` in your browser.
3. Log in using seeded credentials (created via `seed_admin.py` / `seed_workflow_users.py`) or Firebase authentication.

### Role-based operations

| Role | Available actions | Restrictions |
|---|---|---|
| `admin` | System management, user creation/deletion, role administration, analytics, audit view | â€” |
| `doctor` | View/submit/approve/reject notes, review entities, validate ICD codes, use chat | Cannot administer system/users |
| `nurse` | Submit/view notes, edit patient metadata, use chat | Cannot approve/reject notes or view all audits |
| `auditor` | View all audits, review audits, view all notes | Read/audit scope |
| `coder` / `staff` / `patient` | Scoped per `backend/core/roles.py` permission matrix | Restricted to assigned domain |

---

## 11. Project Highlights

### Engineering highlights

- **Local FAISS Vector Index:** Ships with pre-computed `icd_embeddings.npy` and `icd_index.faiss` for immediate semantic ICD-11 search.
- **Deferred Database Initialization:** `backend/main.py` defers MongoDB connection and index creation until the first CRUD request, preventing startup hangs.
- **Zero-Illusion Startup Validation:** `core/env.py` validates critical environment variables at boot and logs degraded state clearly if misconfigured.

### Implementation status summary

| Area | Status | Notes |
|---|---|---|
| Backend API & Middleware | Implemented | 15 route modules, rate limiting, request ID, error handling |
| ICD-11 Semantic Search | Implemented | Local FAISS index + NumPy embeddings |
| Frontend Workspace | Implemented | React 18, TypeScript, Vite 6, Tailwind CSS 4 |
| Test Suites | Implemented | Pytest (`backend/tests/`), Vitest & Playwright (`frontend/`) |

---

## 12. Technical Overview

### Project structure

```text
Enticlinx/
â”‚
â”œâ”€â”€ backend/
â”‚   â”œâ”€â”€ core/               # Config, env validation, exceptions, RBAC roles, session auth
â”‚   â”œâ”€â”€ database/           # MongoDB connection, indexes, validation, seeding
â”‚   â”œâ”€â”€ middleware/         # Auth, error handler, rate limiter, request ID, validation
â”‚   â”œâ”€â”€ ML_core/            # Machine learning core modules
â”‚   â”œâ”€â”€ models/             # Data models
â”‚   â”œâ”€â”€ routes/             # 15 FastAPI route modules (auth, icd, notes, extraction, ws, etc.)
â”‚   â”œâ”€â”€ services/           # AI pipeline and business services
â”‚   â”œâ”€â”€ tests/              # Pytest unit & integration tests
â”‚   â”œâ”€â”€ icd11_codes.csv     # ICD-11 code dataset
â”‚   â”œâ”€â”€ icd_embeddings.npy  # Pre-computed ICD-11 embeddings
â”‚   â”œâ”€â”€ icd_index.faiss     # Pre-built FAISS vector index
â”‚   â””â”€â”€ main.py             # FastAPI application entry point
â”‚
â”œâ”€â”€ frontend/
â”‚   â”œâ”€â”€ public/             # Static assets (logo.png)
â”‚   â”œâ”€â”€ src/                # React 18 + TypeScript source (api, components, pages, store, e2e)
â”‚   â”œâ”€â”€ package.json        # Frontend dependencies and scripts (v6.4.7)
â”‚   â”œâ”€â”€ vite.config.ts      # Vite 6 configuration
â”‚   â”œâ”€â”€ vitest.config.ts    # Vitest configuration
â”‚   â””â”€â”€ playwright.config.ts# Playwright E2E configuration
â”‚
â”œâ”€â”€ monitoring/
â”‚   â””â”€â”€ prometheus.yml      # Prometheus scrape configuration
â”‚
â”œâ”€â”€ .env.example            # Example environment configuration
â”œâ”€â”€ LICENSE                 # MIT License
â”œâ”€â”€ logo.png                # Project logo
â”œâ”€â”€ start_system.bat        # Windows startup script
â””â”€â”€ README.md               # Project documentation
```

### Module responsibilities

| Module | Responsibility | Main implementation |
|---|---|---|
| API Entrypoint | App lifecycle, middleware registration, router mounting | `backend/main.py` |
| RBAC & Auth | Role enum, permission matrix, session/JWT auth | `backend/core/roles.py`, `backend/core/session_auth.py` |
| ICD-11 Search | Vector similarity lookup against FAISS index | `backend/routes/icd.py` |
| Frontend App | Clinical UI, state management, tables, charts | `frontend/src/` |

---

## 13. Security and Reliability

### Authentication & Authorization

- **Authentication:** Managed via `backend/routes/auth.py`, `backend/core/session_auth.py`, and Firebase Admin/Web SDKs.
- **Authorization:** Enforced using the `Role` enum and `PERMISSIONS` matrix in `backend/core/roles.py`.

### Input validation & Secret management

- **Validation:** `middleware/validation_middleware.py` and `core/validation.py` validate incoming payloads.
- **Secrets:** Environment variables are loaded from `.env` (templated by `.env.example`) and validated at startup by `core/env.py`.

### Error handling & Reliability

- **Error Handling:** `global_exception_handler` catches `EnticlinxException` and unexpected errors.
- **Rate Limiting:** In-memory `RateLimiterMiddleware` protects endpoints without requiring Redis.
- **Monitoring:** `/metrics` endpoint exposes Prometheus-compatible metrics.

---

## 14. Testing and Deployment

### Testing strategy

- **Backend:** `pytest` configured via `backend/pyproject.toml` and `pytest.ini` with `asyncio_mode = "auto"`. Covers auth, roles, RBAC workflows, extraction, ICD mapping, notes, jobs, and API integration.
- **Frontend:** `vitest` (`vitest.config.ts`) for unit/component tests and `playwright` (`playwright.config.ts`) for end-to-end browser tests.

### Execute tests

```bash
# Backend
pytest

# Frontend unit tests
cd frontend && npm run test:run

# Frontend E2E tests
cd frontend && npm run test:e2e
```

### Deployment

Production setup scripts are provided in `backend/setup_production.sh` and `frontend/setup_production.sh`. Prometheus scraping is configured in `monitoring/prometheus.yml`.

---

## 15. Future Improvements

### Planned technical improvements

1. **Distributed Rate Limiting:** Add optional Redis-backed rate limiting for multi-worker production deployments.
2. **Automated CI/CD Pipelines:** Add GitHub Actions workflows to run `pytest`, `vitest`, and `playwright` on every pull request.
3. **Expanded Visual Documentation:** Add verified application screenshots and architecture diagrams under `assets/documentation/`.

---

## 16. Skills Demonstrated

### Technical skills

| Skill | Application in this project | Evidence |
|---|---|---|
| Full-Stack Engineering | FastAPI backend + React 18 TypeScript frontend | `backend/main.py`, `frontend/src/` |
| Vector Search & NLP | FAISS index + NumPy embeddings for ICD-11 lookup | `backend/icd_index.faiss`, `backend/routes/icd.py` |
| Security & RBAC | 7-role permission matrix and auth middleware | `backend/core/roles.py`, `backend/middleware/` |
| Testing & Observability | Pytest, Vitest, Playwright, Prometheus metrics | `backend/tests/`, `frontend/src/e2e/`, `monitoring/` |

---

## 17. Author Profile

### Project author

**TheOrionGD**

Creator and lead maintainer of Enticlinx.

### Profiles

- GitHub: [https://github.com/TheOrionGD](https://github.com/TheOrionGD)
- LinkedIn: [https://www.linkedin.com/in/theoriongd/](https://www.linkedin.com/in/theoriongd/)

### Repository contributors

Repository: Enticlinx
  - TheOrionGD (Admin, Accepted): https://github.com/TheOrionGD
  - Gangash12 (Write, Accepted): https://github.com/Gangash12
  - devicharan-prof (Write, Accepted): https://github.com/devicharan-prof

---

## 18. License and Acknowledgements

### License

This project is distributed under the **MIT License**.

See the [LICENSE](LICENSE) file for complete licensing terms.

### Third-party acknowledgements

| Resource | Purpose | Attribution or license |
|---|---|---|
| FastAPI | Python web framework | MIT License |
| FAISS | Vector similarity search | MIT License |
| React & Vite | Frontend UI and build tooling | MIT License |
| ICD-11 | International Classification of Diseases | World Health Organization (WHO) |

### Final note

Enticlinx is an active clinical AI and data platform repository combining local ICD-11 semantic search, role-based clinical workflows, and a modern TypeScript frontend.

---

<p align="center">
  <sub>Powered by Python, FastAPI, FAISS, MongoDB, React 18 & TypeScript Â· Developed and maintained by <a href="https://github.com/TheOrionGD">TheOrionGD</a></sub>
</p>

<p align="center">
  <sub>Part of TheOrionGD Product Line Â· Enticlinx</sub>
</p>

---

## Academic Course Context

This project was built for the following academic course/milestone:

| Field | Details |
|---|---|
| **Semester** | SEM-6 |
| **Course Code** | `CSB1332` |
| **Course Name** | Design Project |
| **Credits** | 2 |
| **Result / Status** | O (Pass) |

---

## 19. Academic Course Mapping

This project was developed as part of the academic coursework undertaken during the Bachelor of Engineering in Computer Science and Engineering.

| Academic Detail | Information |
|---|---|
| Semester | SEM-6 |
| Course Code | CSB1332 |
| Course Name | Design Project |
| Project Directory | Enticlinx |

### Academic Context

Enticlinx fulfills the interdisciplinary engineering goals of **Design Project (`CSB1332`)** by integrating a FastAPI backend, local FAISS vector similarity search over ICD-11 codes (`icd_index.faiss`), MongoDB persistence, Prometheus monitoring, and a React 18 + TypeScript clinical review workspace.

### Concepts Applied

- End-to-End System Design (modular FastAPI routers, MongoDB persistence, and React/TypeScript frontend)
- Semantic Vector Retrieval (local FAISS index and NumPy embeddings for ICD-11 medical code mapping)
- Role-Based Clinical Governance (7-role RBAC across `admin`, `doctor`, `nurse`, `auditor`, `coder`, `staff`, and `patient`)
