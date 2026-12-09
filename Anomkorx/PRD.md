# Product Requirements Document (PRD) — Anomkorx

> **Related Documentation:** [README](README.md) · [Architecture](ARCHITECTURE.md) · [Tech Stack](TECH_STACK.md) · [Design](DESIGN.md) · [Acceptance Criteria](ACCEPTANCE_CRITERIA.md)

---

## 1. Product Overview and Vision

**Anomkorx** is an AI-driven Network Intrusion Detection System (IDS) and Security Information and Event Management (SIEM) platform. It unifies FastAPI microservices, Scikit-Learn (`IsolationForest`) anomaly detection, Snort 3 / Kafka / Redis / ELK integrations, dual-database persistence (PostgreSQL and MongoDB), and a React 19 SOC dashboard.

**Vision:** Empower security analysts and researchers with an integrated, containerized platform capable of detecting both known signature-based threats and novel zero-day network anomalies in real time.

---

## 2. Problem Statement and Objectives

### Problem Statement
Traditional signature-based IDS tools miss novel or obfuscated network attacks, while standalone machine learning scripts lack the streaming, persistence, authentication, and visualization infrastructure required for operational Security Operations Center (SOC) workflows.

### Objectives
1. Provide real-time and batch ML anomaly scoring using `IsolationForest` (`models/isolation_forest.joblib`, `models/scaler.joblib`).
2. Ingest, normalize, and store security events, alerts, and incidents across PostgreSQL and MongoDB.
3. Stream live telemetry, suspicious IPs, and anomaly timelines to a React 19 SOC dashboard via WebSockets (`/ws/analyze`).
4. Enforce role-based access control (RBAC) using JWT authentication and `allow_analyst` route guards.

---

## 3. Target Users and User Personas

| Persona | Role | Primary Needs |
|---|---|---|
| **SOC Analyst** | `analyst` | Real-time anomaly visibility, alert triage, top suspicious IPs, incident tracking |
| **Security Engineer** | `analyst` / `admin` | Automated event ingestion (`/ingest`), Snort 3 / Kafka integration, ML model status monitoring |
| **System Administrator** | Operator | Containerized deployment (`docker-compose.yml`), health checks (`/health`), environment configuration |

---

## 4. Functional Requirements

| ID | Requirement | Description | Status |
|---|---|---|---|
| **FR-01** | Authentication & RBAC | JWT token issuance (`POST /token`), user registration (`POST /users/`), current user (`GET /users/me`), and analyst role enforcement (`allow_analyst`) | Implemented |
| **FR-02** | Anomaly Inference | Real-time (`POST /infer`), batch (`POST /infer/batch`), and model status (`GET /model/status`) using `IsolationForest` and `StandardScaler` | Implemented |
| **FR-03** | Alert & Incident Management | Event ingestion (`POST /ingest`, `POST /ingest/batch`), timeline (`GET /timeline`), top IPs (`GET /ips/top`), and incident listing (`GET /incidents`) | Implemented |
| **FR-04** | WebSocket Streaming | Live `/ws/analyze` stream and `/stats`, `/suspicious-ips`, `/anomalous-ips` telemetry endpoints | Implemented |
| **FR-05** | SOC Dashboard | React 19 UI (`Dashboard.jsx`, `AlertsPage.jsx`, `IncidentsPage.jsx`, `Login.jsx`, `Register.jsx`) | Implemented |

---

## 5. Non-Functional Requirements

- **Security:** Passwords hashed with `passlib[bcrypt]`; API routes protected by JWT (`python-jose[cryptography]`) and `allow_analyst`.
- **Concurrency:** Asynchronous FastAPI + Uvicorn backend with background workers (`analysis-worker`, `soar-worker`, `snort-bridge`).
- **Portability:** Full multi-container orchestration via `docker-compose.yml`; Ubuntu on VMware recommended for Snort 3 / `scapy` raw network access where Windows Firewall blocks access.

---

## 6. User Stories and Use Cases

1. **As a SOC Analyst**, I want to log in and view live anomaly charts and incident tables so I can triage threats immediately.
2. **As a Security Engineer**, I want to ingest batches of security alerts via `/ingest/batch` and score them with `/infer/batch` so that anomalies are automatically flagged.
3. **As an Administrator**, I want to check `/health` and `/model/status` to verify that the API and ML models are operational.

---

## 7. Product Scope and Limitations

- **In Scope:** FastAPI REST/WS API, `IsolationForest` inference, PostgreSQL/MongoDB persistence, Docker Compose SIEM/ELK stack, React 19 SOC dashboard.
- **Out of Scope / Limitations:** Multi-tenant organization management; automated CI/CD pipelines (`.github/workflows` removed); pre-captured UI screenshots.

---

## 8. Dependencies and Constraints

- Requires MongoDB, PostgreSQL, Redis, Elasticsearch, and Kafka for full-stack Docker Compose operation.
- Windows Firewall denies raw network interface access needed by Snort 3 and `scapy`; **VMware running Ubuntu** was utilized during development to bypass this OS-level restriction.

---

## 9. Success Criteria

- `GET /health` returns HTTP 200.
- `test_rbac.py` and `verify_rbac.py` pass for analyst vs. non-analyst access control.
- `npm run build` compiles the React 19 frontend without errors.
