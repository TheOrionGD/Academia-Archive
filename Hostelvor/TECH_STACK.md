# Technology Stack Documentation — Hostelvor

> **Related Documentation:** [README.md](README.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)

---

## 1. Programming Languages

| Language | Scope | Purpose |
|---|---|---|
| **Python 3** | `app/` | Desktop GUI, authentication, business logic, MySQL queries |
| **SQL (MySQL)** | `services/database/gd_hms.sql` | Database and table definitions |
| **HTML5 / CSS3 / JavaScript** | `landing/` | Static presentation landing page and client-side simulator |

---

## 2. Frontend Frameworks and Libraries

- **Desktop GUI (`app/`):** `tkinter` (Python standard library) + `tkcalendar` (`DateEntry` widget in `app/register.py` and dashboards).
- **Web Showcase (`landing/`):** Vanilla HTML5, CSS3, and ES6+ JavaScript (no external frameworks or CDNs).

---

## 3. Backend Frameworks and Runtime

- **Runtime:** Python 3.x.
- **No Web Framework:** `app/` is a direct desktop application, not an HTTP/REST server.

---

## 4. Database Technologies

- **MySQL:** Local relational database (`gd_hms`) on `localhost:3306`.
- **Driver:** `mysql-connector-python` (`import mysql.connector`).

---

## 5. Authentication Technologies

- **`hashlib.sha256`:** Used in `app/login.py` and `app/register.py` to hash passwords before storage/comparison (with a plaintext fallback in `login.py` for legacy entries).

---

## 6. AI/ML Libraries

- None. Hostelvor does not use any AI or machine learning libraries.

---

## 7. External APIs and Integrations

- None. All operations run locally against MySQL (`app/`) or in-memory mock data (`landing/`).

---

## 8. Build Tools and Package Managers

- **`pip`:** Used to install `mysql-connector-python` and `tkcalendar`.
- No `package.json`, `requirements.txt`, or bundler is currently present in the repository.

---

## 9. Infrastructure and Deployment Tools

- Local Python runtime + local MySQL server (e.g., XAMPP, WampServer, or native MySQL service).
- No Docker, Kubernetes, or CI/CD workflows are configured.

---

## 10. Dependency Summary

| Dependency | Type | Verified in |
|---|---|---|
| `tkinter` | Python stdlib | `app/*.py` |
| `hashlib` | Python stdlib | `app/login.py`, `app/register.py` |
| `mysql-connector-python` | PyPI package | `app/db_helper.py`, `app/login.py`, `app/register.py` |
| `tkcalendar` | PyPI package | `app/register.py` |

---

## 11. Configured vs. Operationally Verified Integrations

- **Configured:** MySQL connection in `app/db_helper.py` (`localhost`, `root`, `gd_hms`).
- **Verified via Code Inspection:** All Python modules, SQL schema, and `landing/` assets. Live runtime execution against a local MySQL instance depends on the user's local environment.
