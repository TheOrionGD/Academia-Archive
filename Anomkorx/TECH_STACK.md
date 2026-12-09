# Technology Stack — Anomkorx

> **Related Documentation:** [README](README.md) · [Architecture](ARCHITECTURE.md) · [Database Schema](DATABASE_SCHEMA.md)

---

## 1. Programming Languages

- **Python 3.x:** Backend API, ML inference, SIEM/SOAR workers, and verification scripts.
- **JavaScript (JSX / ESNext):** React 19 SOC dashboard frontend.
- **SQL:** PostgreSQL schema definition (`init.sql`).

---

## 2. Frontend Frameworks and Libraries (`front-end/package.json`)

| Technology | Version | Purpose |
|---|---|---|
| `react` / `react-dom` | `^19.2.4` | Core UI library |
| `react-router-dom` | `^7.14.0` | Client-side routing |
| `@tanstack/react-query` | `^5.96.2` | Server state caching and synchronization |
| `zustand` | `^5.0.12` | Lightweight client state management |
| `axios` | `^1.15.0` | HTTP client (`front-end/src/services/api.js`) |
| `tailwindcss` | `^3.4.19` | Utility-first CSS framework |
| `recharts` | `^3.8.1` | Data visualization charts |
| `lucide-react` | `^1.7.0` | Icon library |
| `react-window` | `^1.8.11` | Windowed list rendering |
| `date-fns` | `^4.1.0` | Date formatting utilities |

---

## 3. Backend Frameworks and Runtime (`back-end/requirements.txt`)

| Technology | Version | Purpose |
|---|---|---|
| `fastapi` | `>=0.103.0` | Async REST and WebSocket API framework |
| `uvicorn` | `>=0.23.2` | ASGI server |
| `websockets` | `>=12.0` | WebSocket protocol support |
| `pydantic-settings` | `>=2.0.0` | Environment and settings management |
| `python-dotenv` | `>=1.0.0` | `.env` file loading |

---

## 4. Database Technologies

| Technology | Driver / ORM | Purpose |
|---|---|---|
| **PostgreSQL** | `sqlalchemy>=2.0.0`, `alembic` | Relational storage for `security_events`, `incidents`, `incident_events`, `anomalies` (`init.sql`) |
| **MongoDB** | `motor>=3.3.0`, `pymongo>=4.5.0` | Async document storage (`back-end/api/models/database.py`) |
| **Redis** | `redis>=5.0.0` | Caching and pub/sub messaging |
| **Elasticsearch** | `elasticsearch>=8.10.0` | SIEM log indexing and search |

---

## 5. Authentication Technologies

- `python-jose[cryptography]>=3.3.0` — JWT token signing and verification.
- `passlib[bcrypt]>=1.7.4` — Bcrypt password hashing.
- `python-multipart>=0.0.6` — OAuth2 form data parsing (`/token`).

---

## 6. AI / ML Libraries

- `scikit-learn>=1.3.0` — `IsolationForest` and `StandardScaler` (`models/isolation_forest.joblib`, `models/scaler.joblib`).
- `pandas>=2.0.0`, `numpy>=1.24.0`, `scipy>=1.10.0`, `joblib>=1.3.0` — Data preprocessing and model serialization.
- `scapy>=2.5.0`, `networkx>=3.1` — Packet inspection and network graph analysis.

---

## 7. External APIs and Integrations

- **Snort 3 / DAQ:** Network intrusion detection (`core/snort_bridge.py`, `scripts/build_snort3.sh`).
- **Apache Kafka:** Distributed event streaming (`aiokafka>=0.8.1`, `kafka:29092`).
- **ELK Stack:** Logstash & Kibana (`docker-compose.yml`).

---

## 8. Build Tools and Package Managers

- **Frontend:** `vite@^8.0.4`, `eslint@^9.39.4`, `postcss@^8.5.9`, `autoprefixer@^10.4.27`.
- **Backend:** `pip` (`requirements.txt`), `alembic` (`back-end/alembic.ini`).

---

## 9. Infrastructure, OS, and Deployment Tools

- **Docker & Docker Compose:** `docker-compose.yml` orchestrates 12 services on `cns-network`.
- **VMware + Ubuntu (Linux):** Utilized as the host/VM environment because Windows Firewall denies raw network interface access required by Snort 3 and `scapy`.

---

## 10. Configured vs. Operationally Verified Integrations

- **Verified in Codebase:** FastAPI API, JWT/RBAC (`test_rbac.py`, `verify_rbac.py`), `IsolationForest` inference, React 19 frontend.
- **Configured via Docker Compose:** Kafka, Zookeeper, Logstash, Kibana, Elasticsearch, Snort 3 bridge.
