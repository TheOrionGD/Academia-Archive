<table align="center" width="100%">
  <tr>
    <td align="center" style="border: 2px solid #C9A227; padding: 28px; background-color: #414A4C;">
      <h1 align="center"><strong>Anomkorx</strong></h1>
      <p align="center">
        <em>An AI-driven Network Intrusion Detection System (IDS) and SIEM platform combining FastAPI, Scikit-Learn (IsolationForest), Snort/Kafka/ELK integrations, and a React 19 SOC dashboard.</em>
      </p>
    </td>
  </tr>
</table>

---

<p align="center">
  <img src="front-end/src/assets/hero.jpg" alt="Anomkorx â€” Project Banner" width="50%" />
</p>

<p align="center">
  [![License](https://img.shields.io/badge/License-Apache--2.0-C9A227?style=flat-square)](LICENSE)
  [![Status](https://img.shields.io/badge/Status-Active%20Development-C0C0C0?style=flat-square)]()
  [![Technology](https://img.shields.io/badge/Built%20With-FastAPI%20%26%20React%2019-D4AF77?style=flat-square)]()
</p>

<p align="center">
  <strong>Real-time network anomaly detection, automated SIEM/SOAR event correlation, and interactive SOC monitoring.</strong>
</p>

---

## 1. Project Title and Tagline

### Anomkorx

**Anomkorx** is an AI-driven Network Intrusion Detection System (IDS) and Security Information and Event Management (SIEM) platform designed to detect anomalous network traffic, ingest security alerts, correlate incidents, and stream live telemetry to a Security Operations Center (SOC) dashboard. It combines a Python/FastAPI backend with Scikit-Learn (`IsolationForest`) inference, Snort/Kafka/ELK/Redis integrations, and a React 19 + Tailwind CSS frontend.

**Tagline:** An AI-driven Network Intrusion Detection System (IDS) and SIEM platform combining FastAPI, Scikit-Learn (`IsolationForest`), Snort/Kafka/ELK integrations, and a React 19 SOC dashboard.

| Project information | Details |
|---|---|
| Project name | Anomkorx |
| Project category | Cybersecurity / Network Intrusion Detection System (IDS) & SIEM |
| Primary domain | Network Security, Anomaly Detection, SOC Operations |
| Development status | Active Development |
| Primary language | Python (Backend) & JavaScript/JSX (Frontend) |
| Main framework | FastAPI (Backend) & React 19 with Vite (Frontend) |
| Repository | https://github.com/TheOrionGD/Anomkorx |
| License | Apache License 2.0 |

### Project identity

Anomkorx distinguishes itself from a generic logging dashboard by unifying packet/IDS ingestion (Snort 3 bridge), distributed event streaming (Kafka, Redis), dual-database persistence (PostgreSQL and MongoDB), unsupervised machine learning anomaly scoring (`IsolationForest`), and an interactive SOC web interface into a single containerized architecture.

The platform is intended for security analysts, SOC operators, and cybersecurity researchers who need to monitor network traffic, inspect anomalous IP addresses, triage alerts, and manage security incidents in real time.

This repository represents a **full-stack web application and distributed backend/SIEM service** with Docker Compose orchestration.

### Project objectives

1. Provide real-time and batch network anomaly detection using a pre-trained Scikit-Learn `IsolationForest` model (`models/isolation_forest.joblib` and `models/scaler.joblib`).
2. Ingest, normalize, and store security events and alerts across PostgreSQL, MongoDB, Redis, and Elasticsearch.
3. Deliver live telemetry, suspicious IP tracking, and alert timelines to SOC analysts via WebSockets (`/ws/analyze`) and REST endpoints.
4. Enforce role-based access control (RBAC) using JWT authentication (`/token`, `/users/`) and analyst-level route guards (`allow_analyst`).

---

## 2. Visual Showcase

### Primary application preview

![Primary application preview](front-end/src/assets/hero.png)

*Figure 1: Existing hero visual asset located at `front-end/src/assets/hero.png`.*

### Additional visual references

> **Note:** No pre-captured application screenshots exist in `assets/documentation/screenshots/` in this repository. Only the verified frontend assets (`front-end/src/assets/hero.png`, `front-end/src/assets/favicon.png`, `front-end/public/favicon.svg`, `front-end/public/icons.svg`) are present.

### Architecture preview

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#414A4C', 'primaryTextColor': '#E5E4E2', 'primaryBorderColor': '#D4AF77', 'lineColor': '#C0C0C0'}}}%%
flowchart TB
    UI["React 19 SOC Dashboard"] <-->|HTTP / WS| API["FastAPI (back-end/api/main.py)"]
    API --> ML["Isolation Forest (core/realtime_ml.py)"]
    API --> SIEM["SIEM Pipeline (core/siem_pipeline.py)"]
    SIEM --> KAFKA["Kafka / Redis / Elasticsearch"]
    API --> DB[("MongoDB & PostgreSQL")]
```

*Figure 2: Verified system architecture diagram from `ARCHITECTURE.md`.*

### Visual asset information

- Main interface: React 19 SOC dashboard (`front-end/src/pages/Dashboard.jsx`, `AlertsPage.jsx`, `IncidentsPage.jsx`).
- Navigation: Sidebar and Header layout (`front-end/src/components/Layout/Sidebar.jsx`, `Header.jsx`, `Layout.jsx`) with React Router (`react-router-dom`).
- Primary workflow: Authenticate via `Login.jsx` / `Register.jsx`, monitor live anomaly charts (`AnomalyChart.jsx`) and incident tables (`IncidentTable.jsx`), and inspect alerts/incidents.
- Responsive behavior: Built with Tailwind CSS (`tailwindcss@^3.4.19`) utility classes.
- Design characteristics: Dark/SOC-oriented dashboard components with Recharts visualizations and Lucide icons (`lucide-react`).

---

## 3. About the Project

### Project overview

Anomkorx is an end-to-end Network Intrusion Detection and SIEM platform. It addresses the challenge of detecting unknown or zero-day network anomalies alongside traditional signature-based IDS alerts (such as Snort 3). By combining FastAPI microservices, background workers (`analysis-worker`, `soar-worker`, `snort-bridge`), an `IsolationForest` ML engine, and a React 19 frontend, Anomkorx provides both automated threat scoring and human-in-the-loop SOC triage.

### Problem statement

Traditional signature-based IDS tools struggle to detect novel attack patterns, while standalone ML scripts lack the persistence, streaming, alerting, and visualization infrastructure required for operational SOC workflows.

### Proposed solution

Anomkorx bridges this gap by:
- Exposing a FastAPI REST and WebSocket API (`back-end/api/main.py`) for event ingestion, ML inference, and live telemetry.
- Running asynchronous background workers for SIEM pipeline processing (`core/siem_pipeline.py`), SOAR automation (`core/soar_worker.py`), and Snort 3 log/alert bridging (`core/snort_bridge.py`).
- Persisting structured events, incidents, and anomaly records in PostgreSQL (`init.sql`) and MongoDB (`back-end/api/models/database.py`), while leveraging Redis, Kafka, and Elasticsearch for streaming and indexing.
- Presenting actionable insights in a React 19 SOC dashboard.

### Target audience

| Audience | Requirement | Relevant functionality |
|---|---|---|
| SOC Analysts | Real-time visibility into network anomalies and incidents | `Dashboard.jsx`, `AlertsPage.jsx`, `IncidentsPage.jsx`, `/ws/analyze` |
| Security Engineers | Automated IDS/SIEM ingestion and ML scoring pipelines | `/ingest`, `/ingest/batch`, `/infer`, `snort-bridge`, `siem_pipeline.py` |
| System Administrators | Containerized deployment and health monitoring | `docker-compose.yml`, `/health`, `/model/status` |

### Project scope

**Included in the current implementation**

- FastAPI backend with JWT authentication, RBAC (`allow_analyst`), and CORS/middleware configuration.
- Real-time and batch ML inference (`/infer`, `/infer/batch`, `/model/status`) using `IsolationForest` and `StandardScaler` (`models/isolation_forest.joblib`, `models/scaler.joblib`).
- Alert ingestion, timeline aggregation, top suspicious IPs, and incident management routes.
- WebSocket streaming (`/ws/analyze`) and live stats endpoints (`/stats`, `/suspicious-ips`, `/anomalous-ips`).
- React 19 + Vite + Tailwind CSS + Recharts SOC dashboard.
- Full Docker Compose stack (`postgres`, `redis`, `elasticsearch`, `zookeeper`, `kafka`, `logstash`, `kibana`, `api`, `analysis-worker`, `soar-worker`, `snort-bridge`, `frontend`).

**Partially implemented**

- Automated CI/CD workflows (`.github/workflows` was removed in commit `edcb089`).
- End-to-end automated test coverage across all microservices.

**Outside the current implementation**

- Pre-captured production UI screenshots in `assets/documentation/`.
- Multi-tenant organization management.

### Current implementation status

The core backend API, ML inference engine, database schemas, Docker Compose orchestration, and React 19 frontend are implemented in the repository. Verification scripts exist in `back-end/` (`test_rbac.py`, `verify_rbac.py`, `api/test_api.py`), `scratch/`, and `scripts/` (`e2e_test.py`).

---

## 4. Why This Project Matters

### Practical problem

Security teams face high volumes of network telemetry and alerts, making manual triage slow and error-prone. Without automated anomaly scoring and centralized incident correlation, suspicious IP activity can go unnoticed.

### Existing challenges

1. **Alert Fatigue:** High volumes of raw network events overwhelm analysts when not aggregated into timelines and incidents.
2. **Unknown Threats:** Signature-only detection misses novel traffic anomalies that deviate from baseline behavior.
3. **Fragmented Tooling:** Separating ML inference, SIEM storage, and SOC visualization slows down incident response.

### Project approach

Anomkorx integrates ML-based anomaly detection directly into the SIEM ingestion and API layer, persisting results to PostgreSQL/MongoDB and streaming updates over WebSockets to a unified React 19 interface.

### Expected benefits

| Area | Expected benefit | Implementation evidence |
|---|---|---|
| Threat Detection | Unsupervised anomaly scoring on network features | `core/realtime_ml.py`, `models/isolation_forest.joblib` |
| SOC Triage | Centralized alert timelines, top IPs, and incident tracking | `api/routes/alerts.py`, `api/routes/incidents.py`, `front-end/src/pages/` |
| Scalability | Asynchronous workers and Kafka/Redis/ELK pipeline | `docker-compose.yml`, `core/siem_pipeline.py`, `core/soar_worker.py` |

### Limitations and practical considerations

- Requires external infrastructure services (MongoDB, PostgreSQL, Redis, Elasticsearch, Kafka) for full-stack operation as configured in `docker-compose.yml` and `.env.example`.
- Default secrets in `docker-compose.yml` must be overridden via environment variables before any production use.

---

## 5. Key Features

### Feature 01 â€” Authentication & Role-Based Access Control (RBAC)

**Purpose:** Secure API endpoints and restrict sensitive ML/incident operations to authorized analysts.

**Description:** Implements JWT token issuance, user registration, password hashing (`passlib[bcrypt]`), and role-based route guards (`allow_analyst`).

**How it works:**

1. Users register via `POST /users/` or authenticate via `POST /token`.
2. `back-end/api/auth.py` validates credentials and issues a signed JWT access token.
3. Protected routes use `back-end/api/auth_guards.py` (`allow_analyst`) to verify the token and user role.

**Technical implementation:** `back-end/api/routes/auth.py`, `back-end/api/auth.py`, `back-end/api/auth_guards.py`, `python-jose[cryptography]`, `passlib[bcrypt]`.

**User benefit:** Prevents unauthorized access to anomaly inference, incident records, and system status.

**Implementation status:** IMPLEMENTED_AND_VERIFIED (`back-end/test_rbac.py`, `back-end/verify_rbac.py`).

### Feature 02 â€” Real-Time & Batch ML Anomaly Inference

**Purpose:** Score network traffic features to identify anomalous behavior.

**Description:** Uses a pre-trained Scikit-Learn `IsolationForest` model and `StandardScaler` to evaluate single or batch feature payloads.

**How it works:**

1. Authenticated analysts submit feature vectors to `POST /infer` or `POST /infer/batch`.
2. `core/realtime_ml.py` scales features using `models/scaler.joblib` and scores them with `models/isolation_forest.joblib`.
3. Anomaly predictions and scores are returned and persisted.

**Technical implementation:** `back-end/api/routes/anomalies.py`, `back-end/core/realtime_ml.py`, `back-end/core/ml_engine.py`, `scikit-learn`, `joblib`.

**User benefit:** Enables automated detection of anomalous network patterns without manual rule writing.

**Implementation status:** IMPLEMENTED_AND_VERIFIED.

### Feature 03 â€” Alert Ingestion, Timeline Analytics & Incident Management

**Purpose:** Ingest security events, aggregate timelines, identify top suspicious IPs, and track incidents.

**Description:** Provides REST endpoints for single/batch alert ingestion, timeline queries, top IP ranking, and incident lifecycle management.

**How it works:**

1. Events are ingested via `POST /ingest` or `POST /ingest/batch` (or analyzed via `POST /analyze`, `POST /analyze-batch`).
2. Services (`alert_service.py`, `incident_service.py`) process and store events in PostgreSQL/MongoDB.
3. Analysts query `GET /timeline`, `GET /ips/top`, and `GET /incidents`.

**Technical implementation:** `back-end/api/routes/alerts.py`, `back-end/api/routes/analysis.py`, `back-end/api/routes/incidents.py`, `back-end/api/services/`.

**User benefit:** Streamlines SOC investigation from raw alert ingestion to incident resolution.

**Implementation status:** IMPLEMENTED_AND_VERIFIED.

### Feature 04 â€” WebSocket Live Telemetry & SOC Dashboard

**Purpose:** Stream real-time analysis results and visualize SOC metrics in the browser.

**Description:** Combines a FastAPI WebSocket endpoint (`/ws/analyze`) and live telemetry routes (`/stats`, `/suspicious-ips`, `/anomalous-ips`) with a React 19 dashboard.

**How it works:**

1. The frontend connects to `/ws/analyze` via `front-end/src/hooks/useSocket.js`.
2. `back-end/api/ws_manager.py` broadcasts live analysis events to connected clients.
3. React components (`AnomalyChart.jsx`, `IncidentTable.jsx`) update in real time.

**Technical implementation:** `back-end/api/routes/websocket.py`, `back-end/api/ws_manager.py`, `front-end/src/pages/Dashboard.jsx`, `recharts`, `@tanstack/react-query`, `zustand`.

**User benefit:** Provides immediate visibility into ongoing network anomalies without manual page refreshes.

**Implementation status:** IMPLEMENTED_AND_VERIFIED.

### Feature inventory

| Feature | Module | Status | Verification evidence |
|---|---|---|---|
| Authentication & RBAC | `back-end/api/routes/auth.py` | Implemented | `back-end/test_rbac.py`, `back-end/verify_rbac.py` |
| ML Anomaly Inference | `back-end/api/routes/anomalies.py` | Implemented | `models/isolation_forest.joblib`, `core/realtime_ml.py` |
| Alert & Incident Management | `back-end/api/routes/alerts.py`, `incidents.py` | Implemented | `API_DOCUMENTATION.md`, `init.sql` |
| WebSocket Live Telemetry | `back-end/api/routes/websocket.py` | Implemented | `ws_manager.py`, `front-end/src/hooks/useSocket.js` |
| SIEM / SOAR / Snort Workers | `back-end/core/` | Implemented | `docker-compose.yml` (`analysis-worker`, `soar-worker`, `snort-bridge`) |

### Supporting capabilities

- Snort 3 integration and build scripts (`scripts/build_snort3.sh`, `scripts/run_snort.sh`, `core/snort_bridge.py`).
- Traffic and threat simulation scripts (`scripts/simulate_network_traffic.py`, `scripts/threat_simulator.py`).
- Database seeding utilities (`back-end/seed_users.py`, `back-end/seed_anomalies.py`).

---

## 6. How It Works

### System execution overview

On startup, `back-end/api/main.py` loads environment variables from the project root `.env`, verifies connectivity to MongoDB Atlas/MongoDB (`connect_to_mongo()`), initializes `SIEMStorage`, and mounts all REST and WebSocket routers. Background workers (`analysis-worker`, `soar-worker`, `snort-bridge`) process queued events asynchronously.

### Primary execution lifecycle

```mermaid
flowchart TD
    A["Application Startup (back-end/api/main.py)"] --> B["Load .env & Verify MongoDB / SIEMStorage"]
    B --> C["Mount FastAPI Routers & WebSocket Manager"]
    C --> D["Client / Sensor Input (HTTP or /ws/analyze)"]
    D --> E["JWT Auth & RBAC Guard (allow_analyst)"]
    E --> F["ML Inference (IsolationForest) & SIEM Pipeline"]
    F --> G["Persist to PostgreSQL / MongoDB / Elasticsearch"]
    G --> H["Broadcast Telemetry via WebSocket / REST"]
    H --> I["Render in React 19 SOC Dashboard"]
```

### Request processing

1. **Input:** JSON payloads via REST (`POST /ingest`, `POST /infer`, `POST /analyze`) or WebSocket frames (`/ws/analyze`).
2. **Validation:** Pydantic models and FastAPI dependency injection (`back-end/api/dependencies.py`, `auth_guards.py`).
3. **Processing:** `realtime_ml.py` scales and scores features; `siem_pipeline.py` and `event_bus.py` route events.
4. **Persistence:** PostgreSQL (`init.sql` tables: `security_events`, `incidents`, `incident_events`, `anomalies`) and MongoDB (`motor`/`pymongo`).
5. **Response:** Structured JSON responses or WebSocket broadcasts.
6. **Error handling:** Startup retry logic (`verify_infrastructure(max_retries=3, delay=1)`) and FastAPI HTTP exception handling.

### Component interaction

The React 19 frontend communicates with the FastAPI backend over HTTP (`axios` in `front-end/src/services/api.js`) and WebSockets (`useSocket.js`). The backend coordinates with Redis, Kafka, Elasticsearch, PostgreSQL, and MongoDB.

### Data lifecycle

Network events enter via Snort/API ingestion, are enriched and scored by the ML engine, stored in PostgreSQL/MongoDB/Elasticsearch, and surfaced to analysts for incident triage.

### Failure handling

`verify_infrastructure` retries MongoDB connections up to 3 times with a 1-second delay and logs storage initialization errors if Redis or Elasticsearch is unavailable.

---

## 7. Technology Stack

### Technology overview

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Language | Python / JavaScript | Python 3.x / ESNext | Backend API & ML / Frontend UI |
| Frontend | React, Vite, Tailwind CSS | React `^19.2.4`, Vite `^8.0.4`, Tailwind `^3.4.19` | SOC Dashboard UI |
| Backend | FastAPI, Uvicorn | FastAPI `>=0.103.0`, Uvicorn `>=0.23.2` | Async REST & WebSocket API |
| Database | PostgreSQL, MongoDB | SQLAlchemy `>=2.0.0`, Motor `>=3.3.0` | Relational & document persistence |
| Authentication | JWT, Bcrypt | `python-jose>=3.3.0`, `passlib>=1.7.4` | Token auth & password hashing |
| ML / Data | Scikit-Learn, Pandas, NumPy | `scikit-learn>=1.3.0`, `pandas>=2.0.0` | `IsolationForest` anomaly detection |
| Streaming / SIEM | Kafka, Redis, Elasticsearch, Snort 3 | `aiokafka>=0.8.1`, `redis>=5.0.0`, `elasticsearch>=8.10.0` | Event streaming, caching, indexing |
| Deployment | Docker, Docker Compose | `docker-compose.yml` | Multi-container orchestration |

### Programming languages

- **Python:** Powers the FastAPI backend, ML inference (`IsolationForest`), SIEM/SOAR workers, and database/API scripts.
- **JavaScript (JSX):** Powers the React 19 frontend, hooks, Zustand store, and Recharts visualizations.

### Frontend technologies

- `react@^19.2.4`, `react-dom@^19.2.4`, `react-router-dom@^7.14.0`
- `@tanstack/react-query@^5.96.2`, `zustand@^5.0.12`, `axios@^1.15.0`
- `tailwindcss@^3.4.19`, `recharts@^3.8.1`, `lucide-react@^1.7.0`, `react-window@^1.8.11`

### Backend technologies

- `fastapi>=0.103.0`, `uvicorn>=0.23.2`, `websockets>=12.0`, `pydantic-settings>=2.0.0`
- `scikit-learn>=1.3.0`, `joblib>=1.3.0`, `scapy>=2.5.0`, `networkx>=3.1`

### Database and storage

- **PostgreSQL (`init.sql`):** Stores `security_events`, `incidents`, `incident_events`, and `anomalies` tables with UUID primary keys.
- **MongoDB (`motor`, `pymongo`):** Configured via `MONGODB_URL` and `DATABASE_NAME`.
- **Redis & Elasticsearch:** Caching, pub/sub, and SIEM log indexing.

### External integrations

| Integration | Purpose | Connection method | Status |
|---|---|---|---|
| Snort 3 | Network intrusion detection | `core/snort_bridge.py` | Configured in `docker-compose.yml` |
| Apache Kafka | Distributed event streaming | `aiokafka` (`kafka:29092`) | Configured in `docker-compose.yml` |
| ELK Stack | Logstash & Kibana visualization | `elasticsearch:9200` | Configured in `docker-compose.yml` |

### Development and build tools

- `vite@^8.0.4` for frontend bundling and dev server.
- `eslint@^9.39.4` for frontend linting.
- `alembic` (`back-end/alembic.ini`) for database migrations.

---

## 8. Application Preview

### Interface overview

The frontend (`front-end/src/`) provides a multi-page SOC interface with protected routes (`ProtectedRoute.jsx`), a persistent `Sidebar.jsx` and `Header.jsx`, and dedicated views for dashboards, alerts, and incidents.

### Dashboard (`front-end/src/pages/Dashboard.jsx`)

**Purpose:** Real-time overview of network anomalies, top suspicious IPs, and recent incidents.

**Main elements:**
- `AnomalyChart.jsx` (Recharts time-series visualization)
- `IncidentTable.jsx` (Recent security incidents)
- Live WebSocket telemetry via `useSocket.js`

**User interaction:** Analysts monitor live anomaly spikes and click into alerts or incidents for triage.

### Alerts & Incidents (`AlertsPage.jsx`, `IncidentsPage.jsx`)

**Purpose:** Detailed inspection of ingested security alerts and incident lifecycle management.

**Main elements:**
- Data hooks (`useAlerts.js`, `useAnomalies.js`, `useIncidents.js`, `useTimeline.js`, `useTopIPs.js`)
- Reusable UI components (`Badge.jsx`, `Card.jsx`)

**User interaction:** Analysts filter alerts, inspect source IPs, and review incident severity and status.

### Responsive behavior

Styled with Tailwind CSS utility classes for desktop and tablet SOC viewports.

---

## 9. Getting Started

### Prerequisites

| Requirement | Minimum version | Purpose |
|---|---|---|
| Python | 3.10+ | Running the FastAPI backend and ML workers |
| Node.js & npm | 18+ | Running and building the React 19 frontend |
| Docker & Docker Compose | Latest | Running the full containerized SIEM/IDS stack |
| VMware + Ubuntu (Linux) | Ubuntu 20.04+ | Recommended host/VM environment for Snort 3, DAQ, and raw packet inspection |

> **OS & Virtualization Note (VMware + Ubuntu):** During development and testing, **Ubuntu running on VMware** was utilized because **Windows Firewall denies/blocks** raw network interface access and packet-level inspection required by Snort 3 (`scripts/build_snort3.sh`, `scripts/build_daq.sh`) and `scapy`. Running Ubuntu in VMware provides native Linux networking, unrestricted `libdaq`/Snort 3 compilation, and reliable local port/socket access for the SIEM/IDS pipeline.

### Clone the repository

```bash
git clone https://github.com/TheOrionGD/Anomkorx.git
cd Anomkorx
```

### Install dependencies

**Backend:**

```bash
cd back-end
pip install -r requirements.txt
```

**Frontend:**

```bash
cd front-end
npm install
```

### Environment configuration

Create a local environment file using the example configuration:

```bash
cp .env.example .env
```

Configure the required variables:

```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=anomkorx
JWT_SECRET_KEY=replace_with_secure_random_key
SECRET_KEY=replace_with_secure_random_key
ENVIRONMENT=development
API_PORT=8000
FRONTEND_PORT=5173
REDIS_URL=redis://localhost:6379
ELASTICSEARCH_URL=http://localhost:9200
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000/ws/analyze
```

| Variable | Required | Purpose |
|---|---|---|
| `MONGODB_URL` | Yes | MongoDB connection string |
| `DATABASE_NAME` | Yes | Target MongoDB database name |
| `JWT_SECRET_KEY` | Yes | Signing key for JWT tokens |
| `SECRET_KEY` | Yes | Application secret key |
| `VITE_API_BASE_URL` | Yes | Backend API base URL for Vite frontend |
| `VITE_WS_URL` | Yes | WebSocket endpoint URL for Vite frontend |

Never commit real credentials or secrets.

### Database setup

PostgreSQL schema initialization is defined in `init.sql` (automatically mounted in `docker-compose.yml`).

```bash
docker compose up -d postgres redis elasticsearch
```

### Start the development environment

**Option A â€” Full Stack via Docker Compose:**

```bash
docker compose up --build
```

**Option B â€” Local Backend & Frontend:**

```bash
# Terminal 1 (Backend)
cd back-end
uvicorn api.main:app --reload --port 8000

# Terminal 2 (Frontend)
cd front-end
npm run dev
```

### Build the application

```bash
cd front-end
npm run build
```

### Run tests

```bash
cd back-end
python test_rbac.py
python verify_rbac.py
```

### Verify installation

Send a request to `GET /health` on the running FastAPI server (`http://localhost:8000/health`) to confirm the API is responsive.

### Troubleshooting

| Problem | Possible cause | Resolution |
|---|---|---|
| MongoDB startup failure | `MONGODB_URL` unreachable or unset | Ensure MongoDB is running and `.env` is configured |
| Frontend API errors | `VITE_API_BASE_URL` mismatch | Verify `VITE_API_BASE_URL` matches the FastAPI port |
| Port conflicts | Another service using 8000, 5173, or 5433 | Use `scripts/clean_port.ps1` or `scripts/clean_port.sh` |

---

## 10. How to Use

### Initial access

Open the React 19 frontend in your browser (default `http://localhost:5173` in dev mode) or access the FastAPI Swagger docs at `http://localhost:8000/docs`.

### Authentication workflow

1. Register a user via `Register.jsx` (`POST /users/`) or seed users with `back-end/seed_users.py`.
2. Log in via `Login.jsx` (`POST /token`) to receive a JWT access token.
3. Subsequent requests include the `Authorization: Bearer <token>` header.

### Main application workflow

1. User logs into the SOC Dashboard.
2. System establishes a WebSocket connection to `/ws/analyze` and fetches initial alerts/incidents.
3. Analyst reviews `AnomalyChart` and `IncidentTable` for high-severity events.
4. Analyst navigates to `AlertsPage` or `IncidentsPage` to inspect specific IPs and anomalies.

### ML Inference Module

**Purpose:** Score network feature vectors for anomalies.

**Instructions:**

1. Authenticate as an analyst user.
2. Send a `POST /infer` or `POST /infer/batch` request with network feature payloads.
3. Inspect the returned anomaly score and prediction (`-1` for anomaly, `1` for normal).

**Expected output:** JSON response containing the prediction and anomaly score.

**Error handling:** Returns `401`/`403` if the user lacks analyst permissions.

### Role-based operations

| Role | Available actions | Restrictions |
|---|---|---|
| Analyst (`allow_analyst`) | Access `/anomalies`, `/infer`, `/infer/batch`, `/model/status`, `/incidents` | Requires valid JWT with analyst role |
| Standard User | Access `/health`, `/users/me` | Restricted from analyst-only ML/incident routes |

### Ending a session

Log out from the frontend UI to clear the stored JWT token from client state.

---

## 11. Project Highlights

### Engineering highlights

- **Dual-Database Architecture:** Combines PostgreSQL (`init.sql`) for relational incident/event tracking with MongoDB (`motor`) for flexible document storage.
- **Pre-Trained ML Integration:** Loads `models/isolation_forest.joblib` and `models/scaler.joblib` directly into `core/realtime_ml.py` for low-latency scoring.
- **Full SIEM/SOAR Container Stack:** Orchestrates 12 services in `docker-compose.yml` including Kafka, Zookeeper, Redis, Elasticsearch, Logstash, Kibana, and Snort 3.

### Important implementation decisions

| Decision | Reason | Technical impact |
|---|---|---|
| FastAPI + Async Workers | High-concurrency I/O for WebSockets and SIEM ingestion | Non-blocking event processing |
| `IsolationForest` | Unsupervised detection of unknown network anomalies | No labeled attack dataset required at inference time |
| React 19 + TanStack Query + Zustand | Reactive SOC UI with caching and lightweight state | Responsive real-time dashboard updates |
| VMware + Ubuntu Environment | Windows Firewall denies raw packet/network access needed by Snort 3 & `scapy` | Enables native Linux networking, DAQ/Snort 3 builds, and reliable IDS traffic capture |

---

## 12. Technical Overview

### Project structure

```text
Anomkorx/
â”‚
â”œâ”€â”€ back-end/
â”‚   â”œâ”€â”€ api/
â”‚   â”‚   â”œâ”€â”€ models/          # SQLAlchemy & Pydantic models, MongoDB connection
â”‚   â”‚   â”œâ”€â”€ repositories/    # SQLite & MongoDB repositories
â”‚   â”‚   â”œâ”€â”€ routes/          # FastAPI routers (auth, alerts, analysis, anomalies, incidents, health, websocket)
â”‚   â”‚   â”œâ”€â”€ services/        # Business logic services
â”‚   â”‚   â”œâ”€â”€ main.py          # FastAPI application entrypoint
â”‚   â”‚   â””â”€â”€ ws_manager.py    # WebSocket connection manager
â”‚   â”œâ”€â”€ core/                # ML engine, SIEM pipeline, SOAR worker, Snort/Kafka bridges
â”‚   â”œâ”€â”€ alembic/             # Database migrations
â”‚   â””â”€â”€ requirements.txt     # Python dependencies
â”‚
â”œâ”€â”€ front-end/
â”‚   â”œâ”€â”€ src/
â”‚   â”‚   â”œâ”€â”€ components/      # Auth, Dashboard, Layout, UI components
â”‚   â”‚   â”œâ”€â”€ hooks/           # Custom hooks (useAlerts, useAnomalies, useIncidents, useSocket, etc.)
â”‚   â”‚   â”œâ”€â”€ pages/           # Dashboard, AlertsPage, IncidentsPage, Login, Register
â”‚   â”‚   â”œâ”€â”€ services/        # Axios API client
â”‚   â”‚   â””â”€â”€ store/           # Zustand state store
â”‚   â””â”€â”€ package.json         # Frontend dependencies
â”‚
â”œâ”€â”€ models/                  # Pre-trained isolation_forest.joblib & scaler.joblib
â”œâ”€â”€ scripts/                 # Snort build scripts, traffic simulators, demo & cleanup scripts
â”œâ”€â”€ config/                  # Configuration files
â”œâ”€â”€ docker/                  # Dockerfiles
â”œâ”€â”€ docker-compose.yml       # Multi-container orchestration
â”œâ”€â”€ init.sql                 # PostgreSQL schema
â”œâ”€â”€ .env.example             # Environment variable template
â””â”€â”€ LICENSE                  # Apache License 2.0
```

### Module responsibilities

| Module | Responsibility | Main implementation |
|---|---|---|
| API Layer | HTTP/WS routing, auth, dependency injection | `back-end/api/main.py`, `back-end/api/routes/` |
| Core Engine | ML inference, SIEM/SOAR pipelines, bridges | `back-end/core/realtime_ml.py`, `siem_pipeline.py` |
| Frontend UI | SOC dashboard, charts, tables, auth views | `front-end/src/pages/`, `front-end/src/components/` |

---

## 13. Security and Reliability

### Authentication

JWT-based authentication (`python-jose[cryptography]`) with bcrypt password hashing (`passlib[bcrypt]`).

### Authorization

Role-based access control enforced via `allow_analyst` in `back-end/api/auth_guards.py`.

### Secret management

Environment variables are loaded from `.env` at runtime (`python-dotenv`). `.env.example` provides a safe template without secrets.

### Known limitations

- Default fallback secrets in `docker-compose.yml` must be replaced in production.
- Automated security scanning and CI/CD pipelines are not currently active.

---

## 14. Testing and Deployment

### Testing strategy

Verification scripts are located in `back-end/` (`test_rbac.py`, `verify_rbac.py`, `api/test_api.py`), `scripts/` (`e2e_test.py`, `test_pipeline.sh`), and `scratch/`.

### Execute tests

```bash
cd back-end
python test_rbac.py
python verify_rbac.py
```

### Build verification

```bash
cd front-end
npm run build
```

### Deployment architecture

Containerized via `docker-compose.yml` with dedicated services for `postgres`, `redis`, `elasticsearch`, `zookeeper`, `kafka`, `logstash`, `kibana`, `api`, `analysis-worker`, `soar-worker`, `snort-bridge`, and `frontend` on `cns-network`.

---

## 15. Future Improvements

### Planned technical improvements

1. **CI/CD Pipeline Restoration:** Reintroduce automated linting, testing, and Docker image builds.
2. **Expanded Test Suite:** Add comprehensive unit and integration tests for all `core/` workers and React components.
3. **Model Retraining Pipeline:** Automate periodic retraining of `IsolationForest` using feedback loop data (`core/feedback_loop.py`).

---

## 16. Skills Demonstrated

### Technical skills

| Skill | Application in this project | Evidence |
|---|---|---|
| Full-Stack Development | FastAPI backend + React 19 frontend | `back-end/api/main.py`, `front-end/src/` |
| Machine Learning | `IsolationForest` anomaly detection | `back-end/core/realtime_ml.py`, `models/` |
| SIEM / Distributed Systems | Kafka, Redis, Elasticsearch, Snort 3 orchestration | `docker-compose.yml`, `back-end/core/` |
| Security Engineering | JWT authentication & RBAC guards | `back-end/api/auth.py`, `auth_guards.py` |

---

## 17. Author Profile

### Project author

**TheOrionGD**

Creator and maintainer of the Anomkorx repository.

### Profiles

- GitHub: [https://github.com/TheOrionGD](https://github.com/TheOrionGD)
- LinkedIn: [https://www.linkedin.com/in/theoriongd/](https://www.linkedin.com/in/theoriongd/)

### Repository contributors

- TheOrionGD (Admin, Accepted): https://github.com/TheOrionGD
- GRISH-SWIZZ (Write, Accepted): https://github.com/GRISH-SWIZZ
- Girijesh26 (Write, Accepted): https://github.com/Girijesh26
- Hariprakash1000 (Write, Accepted): https://github.com/Hariprakash1000

---

## 18. License and Acknowledgements

### License

This project is distributed under the **Apache License 2.0**.

See the [LICENSE](LICENSE) file for complete licensing terms.

### Third-party acknowledgements

| Resource | Purpose | Attribution or license |
|---|---|---|
| FastAPI | Backend web framework | MIT License |
| Scikit-Learn | Machine learning (`IsolationForest`) | BSD 3-Clause License |
| React & Vite | Frontend UI & build tooling | MIT License |
| Snort 3 / ELK / Kafka | IDS & SIEM infrastructure | Respective open-source licenses |

### Final note

Anomkorx is an actively developed AI-driven IDS and SIEM platform combining machine learning anomaly detection, distributed event processing, and a React 19 SOC dashboard.

---

<p align="center">
  <sub>Powered by FastAPI, Scikit-Learn, React 19 & Docker Â· Developed and maintained by <a href="https://github.com/TheOrionGD">TheOrionGD</a></sub>
</p>

<p align="center">
  <sub>Part of TheOrionGD Product Line Â· Anomkorx</sub>
</p>

---

## Academic Course Context

This project was built for the following academic course/milestone:

| Field | Details |
|---|---|
| **Semester** | SEM-6 |
| **Course Code** | `CSB1323` |
| **Course Name** | Cryptography and Network Security |
| **Credits** | 4 |
| **Result / Status** | B+ (Pass) |

---

## 19. Academic Course Mapping

This project was developed as part of the academic coursework undertaken during the Bachelor of Engineering in Computer Science and Engineering.

| Academic Detail | Information |
|---|---|
| Semester | SEM-6 |
| Course Code | CSB1323 |
| Course Name | Cryptography and Network Security |
| Project Directory | Anomkorx |

### Academic Context

Anomkorx applies network security monitoring, intrusion detection, and access control concepts from **Cryptography and Network Security (`CSB1323`)** by combining Snort 3 alert bridging, `IsolationForest` anomaly scoring, JWT authentication, and role-based access control (`allow_analyst`) in a FastAPI and React 19 SIEM/SOC platform.

### Concepts Applied

- Network Intrusion Detection (Snort 3 bridge and ML-based anomaly scoring with `IsolationForest`)
- Authentication and Role-Based Access Control (JWT `/token` issuance and `allow_analyst` route guards)
- Security Information and Event Management (SIEM/SOAR event correlation across Kafka, Redis, Elasticsearch, PostgreSQL, and MongoDB)
