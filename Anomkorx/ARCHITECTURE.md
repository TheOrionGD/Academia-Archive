# System Architecture — Anomkorx

> **Related Documentation:** [README](README.md) · [Tech Stack](TECH_STACK.md) · [Database Schema](DATABASE_SCHEMA.md) · [API Documentation](API_DOCUMENTATION.md)

---

## 1. Architecture Overview

Anomkorx follows a **microservices-oriented, event-driven architecture** orchestrated via `docker-compose.yml`. It separates the React 19 SOC frontend, FastAPI REST/WebSocket API, asynchronous ML/SIEM/SOAR workers, and persistence/streaming layers.

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#414A4C', 'primaryTextColor': '#E5E4E2', 'primaryBorderColor': '#D4AF77', 'lineColor': '#C0C0C0'}}}%%
flowchart TB
    UI["React 19 SOC Dashboard"] <-->|HTTP / WS| API["FastAPI (back-end/api/main.py)"]
    API --> ML["Isolation Forest (core/realtime_ml.py)"]
    API --> SIEM["SIEM Pipeline (core/siem_pipeline.py)"]
    SIEM --> KAFKA["Kafka / Redis / Elasticsearch"]
    API --> DB[("MongoDB & PostgreSQL")]
```

---

## 2. Architecture Style and Design Decisions

- **Async API + Background Workers:** FastAPI handles HTTP/WebSocket concurrency while `analysis-worker`, `soar-worker`, and `snort-bridge` process heavy or continuous workloads asynchronously.
- **Dual-Database Persistence:** PostgreSQL (`init.sql`) stores structured relational tables (`security_events`, `incidents`, `incident_events`, `anomalies`), while MongoDB (`motor`) handles flexible document storage.
- **VMware + Ubuntu Host Environment:** Chosen over native Windows for IDS/packet capture because Windows Firewall denies raw network interface access required by Snort 3 and `scapy`.

---

## 3. Frontend Architecture (`front-end/src/`)

- **Routing:** `react-router-dom` with `ProtectedRoute.jsx` wrapping authenticated SOC views (`Dashboard.jsx`, `AlertsPage.jsx`, `IncidentsPage.jsx`).
- **State & Data:** `@tanstack/react-query` for server state, `zustand` (`useStore.js`) for client state, `axios` (`services/api.js`) for REST calls, and `useSocket.js` for `/ws/analyze`.

---

## 4. Backend Architecture (`back-end/`)

- **API Layer (`back-end/api/`):** `main.py`, `auth.py`, `auth_guards.py`, `dependencies.py`, `ws_manager.py`, `routes/`, `services/`, `repositories/`, `models/`.
- **Core Engine (`back-end/core/`):** `realtime_ml.py`, `ml_engine.py`, `siem_pipeline.py`, `soar_worker.py`, `snort_bridge.py`, `kafka_bridge.py`, `event_bus.py`, `worker.py`.

---

## 5. Request-Response Lifecycle & Data Flow

1. Client or sensor sends an event/request to FastAPI (`POST /ingest`, `POST /infer`, or `WS /ws/analyze`).
2. `auth_guards.py` validates the JWT token and `allow_analyst` role where required.
3. `realtime_ml.py` scales features (`models/scaler.joblib`) and runs `IsolationForest` (`models/isolation_forest.joblib`).
4. Results are persisted to PostgreSQL/MongoDB and broadcast to connected SOC clients via `ws_manager.py`.

---

## 6. Deployment Architecture (`docker-compose.yml`)

12 containerized services on `cns-network`: `postgres`, `redis`, `elasticsearch`, `zookeeper`, `kafka`, `logstash`, `kibana`, `api`, `analysis-worker`, `soar-worker`, `snort-bridge`, and `frontend`.

---

## 7. Known Architectural Limitations

- Requires all backing services (MongoDB, PostgreSQL, Redis, Elasticsearch) to be reachable for full-stack operation.
- Default fallback credentials in `docker-compose.yml` must be overridden in production.
