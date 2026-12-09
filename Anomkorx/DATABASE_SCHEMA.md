# Database Schema — Anomkorx

> **Related Documentation:** [README](README.md) · [Architecture](ARCHITECTURE.md) · [API Documentation](API_DOCUMENTATION.md)

---

## 1. Database Technology and Configuration

Anomkorx uses a **dual-database** architecture:
- **PostgreSQL (`init.sql`):** Relational schema managed via SQLAlchemy (`>=2.0.0`) and Alembic (`back-end/alembic.ini`).
- **MongoDB (`back-end/api/models/database.py`):** Async document database connected via `motor` / `pymongo` using `MONGODB_URL` and `DATABASE_NAME`.

---

## 2. PostgreSQL Tables (`init.sql`)

### `security_events`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | Primary Key | Unique event identifier |
| `timestamp` | `TIMESTAMP` | — | Event occurrence time |
| `source` | `VARCHAR` | — | Event source (e.g., Snort, API) |
| `event_type` | `VARCHAR` | — | Classification of event |
| `severity` | `INTEGER` | `0–10` | Severity score |
| `message` | `TEXT` | — | Human-readable event message |
| `raw_data` | `JSONB` | — | Raw event payload |
| `created_at` | `TIMESTAMP` | — | Record creation timestamp |

### `incidents`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | Primary Key | Unique incident identifier |
| `title` | `VARCHAR` | — | Incident title |
| `description` | `TEXT` | — | Detailed description |
| `severity` | `INTEGER` | `1–10` | Incident severity |
| `status` | `VARCHAR` | Default `'open'` | Current incident status |
| `created_at` | `TIMESTAMP` | — | Creation timestamp |
| `updated_at` | `TIMESTAMP` | — | Last update timestamp |
| `resolved_at` | `TIMESTAMP` | Nullable | Resolution timestamp |
| `assignee` | `VARCHAR` | Nullable | Assigned analyst |

### `incident_events`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | Primary Key | Join record identifier |
| `incident_id` | `UUID` | Foreign Key -> `incidents.id` | Linked incident |
| `event_id` | `UUID` | Foreign Key -> `security_events.id` | Linked security event |
| `added_at` | `TIMESTAMP` | — | Association timestamp |

### `anomalies`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `UUID` | Primary Key | Unique anomaly identifier |
| `timestamp` | `TIMESTAMP` | — | Detection timestamp |
| `score` | `DOUBLE PRECISION` | — | `IsolationForest` anomaly score |
| `features` | `JSONB` | — | Input feature vector |
| `prediction` | `INTEGER` | — | Model prediction (`-1` anomaly, `1` normal) |
| `created_at` | `TIMESTAMP` | — | Record creation timestamp |

---

## 3. MongoDB & Seeding

- **Connection:** `connect_to_mongo()` in `back-end/api/models/database.py` is called during FastAPI startup (`verify_infrastructure`).
- **Seed Scripts:** `back-end/seed_users.py`, `back-end/seed_anomalies.py`, `back-end/seed_test_anomalies.py`.
