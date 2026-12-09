# System Architecture — Hostelvor

> **Related Documentation:** [README.md](README.md) · [TECH_STACK.md](TECH_STACK.md) · [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md) · [USER_FLOW.md](USER_FLOW.md)

---

## 1. Architecture Overview

Hostelvor follows a **two-surface modular architecture**:
1. **Core Desktop Application (`app/`):** A monolithic Python/Tkinter desktop client that connects directly to a local MySQL database (`gd_hms`) via `mysql.connector`.
2. **Interactive Landing Showcase (`landing/`):** A decoupled static HTML/CSS/JavaScript web page that simulates the Student and Warden panels using in-memory mock data.

---

## 2. Architecture Style and Design Decisions

- **Direct Client-to-DB (Desktop):** Appropriate for a local academic DBMS project; avoids running a separate HTTP server.
- **Shared Helper Modules:** `app/db_helper.py` centralizes MySQL connection handling, and `app/gui_helper.py` centralizes Tkinter styling.
- **Decoupled Web Showcase:** `landing/` has zero backend dependencies so reviewers can test workflows immediately in any browser.

---

## 3. System Architecture Diagram

```mermaid
flowchart TB
    subgraph Desktop["Core Desktop System (app/)"]
        HP["homepage.py"] --> LG["login.py"]
        LG --> RG["register.py"]
        LG -->|role = hosteller| HD["hosteller_dashboard.py"]
        LG -->|role = warden| WD["warden_dashboard.py"]
        LG & RG & HD & WD --> DBH["db_helper.py"]
        HP & LG & RG & HD & WD --> GUI["gui_helper.py"]
    end

    subgraph Database["MySQL Database (services/database/gd_hms.sql)"]
        DB[("gd_hms\n(users, hostellers, attendance,\noutpass_requests, warden)")]
    end

    subgraph Showcase["Interactive Landing Showcase (landing/)"]
        IDX["index.html"] --> CSS["style.css"]
        IDX --> JS["app.js (Mock State)"]
    end

    DBH -->|mysql.connector\nlocalhost:3306| DB

    style Desktop fill:#414A4C,stroke:#C9A227,color:#ffffff
    style Database fill:#414A4C,stroke:#C0C0C0,color:#ffffff
    style Showcase fill:#414A4C,stroke:#D4AF77,color:#ffffff
```

---

## 4. Module Responsibilities

| Module | Responsibility |
|---|---|
| `app/homepage.py` | Entry point, navbar, capabilities grid, launches `login.py` |
| `app/login.py` | Authentication, theme toggle, role-based dashboard routing |
| `app/register.py` | Extended 11-field hosteller registration |
| `app/hosteller_dashboard.py` | Student profile, attendance marking, outpass requests/history |
| `app/warden_dashboard.py` | Attendance logs/summaries, outpass approvals, roster filters, birthday alerts |
| `app/db_helper.py` | MySQL connection factory & error dialog |
| `app/gui_helper.py` | Shared `THEME` palette and widget styling helpers |
| `landing/index.html`, `app.js`, `style.css` | Standalone interactive browser simulator |

---

## 5. Data Flow & Authentication Flow

1. User launches `app/homepage.py` and opens `app/login.py`.
2. `login.py` connects to `gd_hms` via `db_helper.get_db_connection()`.
3. `login_user()` hashes the input password with `hashlib.sha256` and queries `users`.
4. On match, `login.py` destroys the login window and invokes `open_hosteller_dashboard(username)` or `open_warden_dashboard(username)`.

---

## 6. Known Architectural Limitations

- No REST API layer between `landing/` and `app/`.
- Database credentials are hardcoded in `app/db_helper.py`.
- Synchronous database calls run on the Tkinter UI thread.
