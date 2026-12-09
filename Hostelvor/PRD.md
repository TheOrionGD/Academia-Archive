# Product Requirements Document (PRD) — Hostelvor

> **Related Documentation:** [README.md](README.md) · [DESIGN.md](DESIGN.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [TASK.md](TASK.md) · [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md)

---

## 1. Product Overview and Vision

**Hostelvor** is a role-based campus hostel management system developed as an academic semester DBMS project. It consists of:
- **Core Desktop Application (`app/`):** A Python/Tkinter desktop application connected to a MySQL database (`gd_hms`).
- **Interactive Landing Showcase (`landing/`):** A static HTML5/CSS3/JavaScript presentation page that simulates the Student and Warden workflows using client-side mock state.

**Vision:** Provide a simple, reliable, role-separated desktop tool for campus hostel administration—digitizing daily attendance, outpass approvals, student registration, and roster filtering.

---

## 2. Problem Statement and Objectives

### Problem Statement
Manual or spreadsheet-based hostel administration introduces:
1. Inconsistent daily attendance tracking (`Present`, `Absent`, `Leave`).
2. Slow, paper-based outpass request and approval workflows.
3. Difficulty filtering student rosters by hostel, department, or year of study.
4. Friction when demonstrating a local desktop + MySQL project during academic reviews.

### Objectives
1. Enforce role-based access control separating **Hosteller** and **Warden** workflows.
2. Centralize student, attendance, and outpass data in a relational MySQL database (`gd_hms`).
3. Provide an intuitive Tkinter desktop UI with shared styling (`app/gui_helper.py`).
4. Include a zero-dependency browser simulator (`landing/index.html`) for instant demonstrations.

---

## 3. Target Users and Personas

| Persona | Role | Primary Needs | Relevant Module |
|---|---|---|---|
| **Hosteller (Student)** | `hosteller` | View profile, mark daily attendance, submit/cancel outpass requests | `app/hosteller_dashboard.py` |
| **Warden (Administrator)** | `warden` | Review attendance logs/summaries, approve/reject outpasses, filter rosters, view birthday alerts | `app/warden_dashboard.py` |
| **Academic Evaluator** | Reviewer | Inspect database schema and test workflows without configuring MySQL | `landing/index.html` |

---

## 4. Functional Requirements

| ID | Requirement | Status | Source |
|---|---|---|---|
| FR-01 | User registration with 11 profile fields and DOB picker | **Implemented** | `app/register.py` |
| FR-02 | Role-based login with SHA-256 verification and light/dark theme toggle | **Implemented** | `app/login.py` |
| FR-03 | Hosteller profile viewing | **Implemented** | `app/hosteller_dashboard.py` |
| FR-04 | Hosteller daily attendance marking (`P`, `A`, `L`) | **Implemented** | `app/hosteller_dashboard.py` |
| FR-05 | Outpass request submission and history/cancellation | **Implemented** | `app/hosteller_dashboard.py` |
| FR-06 | Warden attendance log viewing and summary reporting | **Implemented** | `app/warden_dashboard.py` |
| FR-07 | Warden outpass approval and rejection | **Implemented** | `app/warden_dashboard.py` |
| FR-08 | Warden hosteller directory, dynamic filtering, and birthday alerts | **Implemented** | `app/warden_dashboard.py` |
| FR-09 | Interactive browser-based workflow simulator | **Implemented** | `landing/index.html`, `landing/app.js` |

---

## 5. Non-Functional Requirements

- **Usability:** Centered Tkinter windows (`center_window`), consistent Segoe UI typography, and flat hover-styled buttons (`app/gui_helper.py`).
- **Reliability:** Graceful database connection error dialogs (`app/db_helper.py`) when MySQL is unreachable.
- **Security:** SHA-256 password hashing in `login.py` and `register.py`, parameterized SQL queries (`%s`).
- **Portability:** Standalone static `landing/` showcase runs in any modern browser without a build step.

---

## 6. User Stories and Use Cases

- **As a Hosteller**, I want to register my profile and log in so that I can mark my daily attendance and submit outpass requests.
- **As a Hosteller**, I want to view my outpass history and cancel pending requests if my plans change.
- **As a Warden**, I want to view pending outpass requests and approve or reject them in one click.
- **As a Warden**, I want to filter hostellers and see today's birthday alerts so I can manage the hostel roster efficiently.

---

## 7. Product Scope and Limitations

### In Scope (Implemented)
- Desktop Tkinter application (`app/`) with MySQL persistence (`gd_hms`).
- Static HTML/CSS/JS showcase (`landing/`) with mock state.

### Out of Scope / Limitations
- No REST/HTTP API connecting `landing/` to `app/` or MySQL.
- `app/db_helper.py` uses hardcoded `DB_CONFIG` rather than `.env` variables.
- `services/database/gd_hms.sql` has a missing comma on line 60 (`users` table).
- No automated test suite.

---

## 8. Dependencies and Constraints

- Python 3.x with `tkinter` (built-in), `mysql-connector-python`, and `tkcalendar`.
- Local MySQL server running on `localhost:3306` with database `gd_hms`.

---

## 9. Success Criteria

- Users can register, log in, and be routed to the correct role dashboard.
- Attendance and outpass records persist in MySQL across sessions.
- `landing/index.html` demonstrates both Student and Warden panels without errors.

---

## 10. Current Implementation Status vs. Planned Requirements

| Area | Current Status | Planned Next Step |
|---|---|---|
| Core Desktop App (`app/`) | **Implemented** | Load `DB_CONFIG` from `.env` |
| Database Schema (`gd_hms.sql`) | **Partially Implemented** (line 60 syntax fix needed) | Fix comma & add foreign keys |
| Landing Simulator (`landing/`) | **Implemented** (mock data) | Optional API integration |
| Automated Testing | **Planned** | Add unit tests for helpers |
