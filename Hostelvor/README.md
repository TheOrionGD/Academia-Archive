<table align="center" width="100%">
  <tr>
    <td align="center" style="border: 2px solid #C9A227; padding: 28px; background-color: #414A4C;">
      <h1 align="center"><strong>Hostelvor</strong></h1>
      <p align="center">
        <em>A role-based desktop hostel management system built with Python, Tkinter, and MySQL, paired with an interactive web presentation simulator.</em>
      </p>
    </td>
  </tr>
</table>

---

<p align="center">
  <img src="landing/assets/hero.png" alt="Hostelvor â€” Project Banner" width="100%" />
</p>

<p align="center">
  [![License](https://img.shields.io/badge/License-MIT-C9A227?style=flat-square)](LICENSE)
  [![Status](https://img.shields.io/badge/Status-Academic%20Semester%20Project-C0C0C0?style=flat-square)]()
  [![Technology](https://img.shields.io/badge/Built%20With-Python%20%7C%20Tkinter%20%7C%20MySQL-D4AF77?style=flat-square)]()
</p>

<p align="center">
  <strong>Role-based campus hostel administration for attendance tracking, outpass auditing, student registration, and warden oversight.</strong>
</p>

---

## 1. Project Title and Tagline

### Hostelvor

Hostelvor is a desktop-first hostel management system developed as an academic semester DBMS project. It combines a Python/Tkinter desktop application backed by a MySQL database (`gd_hms`) with a standalone static HTML/CSS/JavaScript presentation landing page that simulates the student and warden workflows in the browser.

**Tagline:** Secure, role-based desktop hostel administration for campuses.

| Project information | Details |
|---|---|
| Project name | Hostelvor |
| Project category | Desktop Application & Interactive Web Presentation |
| Primary domain | Campus Hostel Administration |
| Development status | Academic Semester Submission (Completed Core Prototype) |
| Primary language | Python 3 (Backend/GUI), HTML/CSS/JavaScript (Frontend Showcase) |
| Main framework | Tkinter (Desktop GUI), MySQL (`mysql-connector-python`) |
| Repository | [https://github.com/TheOrionGD/Hostelvor](https://github.com/TheOrionGD/Hostelvor) |
| License | MIT License |

### Project identity

Hostelvor is distinguished by its dual-surface structure:

1. **Desktop Management Application (`app/`)**: A multi-window Tkinter application that connects directly to a local MySQL database (`gd_hms`) to manage hosteller profiles, daily attendance (`P`, `A`, `L`), outpass requests (`Pending`, `Approved`, `Rejected`), and warden administrative tools.
2. **Interactive Web Simulator (`landing/`)**: A self-contained, zero-dependency HTML/CSS/JS landing page that visually demonstrates the system's database schema and lets reviewers test both the Student Panel and Warden Panel using client-side mock state.

### Project objectives

1. Provide role-based access control separating **Hosteller** and **Warden** workflows.
2. Digitize daily hostel attendance logging and summary reporting.
3. Streamline student outpass request submission, history tracking, and warden approval/rejection.
4. Offer a clean, responsive desktop interface with shared styling (`gui_helper.py`) and an interactive web-based project showcase (`landing/`).

---

## 2. Visual Showcase

### Primary application preview

![Primary application preview](landing/assets/hero.png)

*Figure 1: Hostelvor dashboard illustration from `landing/assets/hero.png`.*

### Additional visual references

| Preview | Description |
|---|---|
| ![Hostelvor Logo](landing/assets/LOGO%20.png) | Application logo (`landing/assets/LOGO .png`) used as the favicon and brand mark in the web presentation. |

### Architecture preview

No pre-rendered architecture diagram image is stored in the repository; see Section 6 for the Mermaid execution lifecycle diagram.

### Visual asset information

- Main interface: Tkinter desktop windows (`homepage.py`, `login.py`, `register.py`, `hosteller_dashboard.py`, `warden_dashboard.py`) using a Slate/Indigo/Emerald/Rose/Amber palette defined in `app/gui_helper.py`.
- Navigation: Top navbar in `homepage.py` and role-specific action buttons on each dashboard.
- Primary workflow: Launch `homepage.py` -> open `login.py` -> authenticate as `hosteller` or `warden` -> open the respective dashboard.
- Responsive behavior: Desktop Tkinter windows use fixed centered dimensions via `center_window(root, width, height)`; the `landing/` web showcase uses CSS Grid and Flexbox for responsive layout.
- Design characteristics: Flat buttons with hover states, Segoe UI typography, and emoji-prefixed labels in the desktop UI; glassmorphic cards and dark-mode glow accents in the web showcase.

---

## 3. About the Project

### Project overview

Hostelvor was built to digitize routine hostel administration tasksâ€”such as attendance marking, outpass approvals, student directory filtering, and birthday remindersâ€”into a unified desktop application backed by a relational MySQL database. The repository also includes academic review artifacts (`CGB1221_DBMS_Review.pdf` and `CGB1221_DBMS_Review.pptx`) and a static web presentation (`landing/index.html`) designed to explain and simulate the Python/Tkinter/MySQL system without requiring a live database setup.

### Problem statement

Manual or spreadsheet-based hostel management makes it difficult to:
- Track daily student attendance (`Present`, `Absent`, `Leave`) consistently.
- Audit and approve student outpass requests with clear status tracking.
- Filter student rosters dynamically by hostel, department, or year of study.
- Identify upcoming or same-day student birthdays for campus notices.

### Proposed solution

Hostelvor addresses these challenges with:
- A centralized MySQL schema (`gd_hms`) storing users, hostellers, attendance logs, outpass requests, and warden records.
- Role-based Tkinter dashboards tailored to **Hostellers** (self-service attendance, outpass requests, profile viewing) and **Wardens** (attendance summaries, outpass approvals, roster filtering, birthday alerts).
- A client-side web simulator (`landing/app.js`) that mirrors these workflows for quick demonstration.

### Target audience

| Audience | Requirement | Relevant functionality |
|---|---|---|
| Hostellers (Students) | View profile, mark daily attendance, submit and track outpass requests | `hosteller_dashboard.py` |
| Wardens (Administrators) | Review attendance summaries, approve/reject outpasses, filter student rosters, view birthday alerts | `warden_dashboard.py` |
| Evaluators / Reviewers | Inspect database schema and test workflows without configuring MySQL | `landing/index.html`, `landing/app.js` |

### Project scope

**Included in the current implementation**

- Desktop homepage, login portal (with light/dark theme toggle), and extended hosteller registration form.
- Hosteller dashboard: profile view, attendance management, outpass request submission, and outpass history/cancellation.
- Warden dashboard: attendance viewing, attendance summary, outpass approval/rejection, hosteller directory, dynamic roster filtering, and birthday alerts.
- Static web presentation with an interactive client-side simulator for both roles.

**Partially implemented**

- `services/database/gd_hms.sql` defines the `gd_hms` schema, but line 60 in the `users` table definition is missing a trailing comma before `PRIMARY KEY (user_id)`.
- `.env.example` exists as a placeholder; `app/db_helper.py` currently uses hardcoded `DB_CONFIG` values (`localhost`, `root`, `""`, `gd_hms`).

**Outside the current implementation**

- Live HTTP/REST API connecting `landing/` to `app/` or MySQL (the frontend uses mock state in `landing/app.js`).
- Automated unit or integration test suites.
- Containerization (Docker) or CI/CD pipelines.

### Current implementation status

The core desktop application (`app/`) and database schema (`services/database/gd_hms.sql`) are implemented as an academic semester project. The web showcase (`landing/`) is complete as a standalone interactive demo.

---

## 4. Why This Project Matters

### Practical problem

Campus hostels manage hundreds of students daily. Without a structured database and role-based interface, tracking attendance, verifying outpass permissions, and locating student records become error-prone and time-consuming.

### Existing challenges

1. **Fragmented Records:** Paper logs and disconnected spreadsheets make attendance and outpass auditing slow.
2. **Lack of Role Separation:** Students and wardens need different views and permissions over the same underlying data.
3. **Demonstration Friction:** Showcasing a desktop + MySQL project in an academic review often requires local database setup; Hostelvor solves this by bundling a browser-based simulator.

### Project approach

Hostelvor separates database connectivity (`db_helper.py`), shared UI styling (`gui_helper.py`), authentication (`login.py`, `register.py`), and role-specific dashboards (`hosteller_dashboard.py`, `warden_dashboard.py`) into modular Python files. Passwords are hashed with SHA-256 (with a legacy plaintext fallback in `login.py`).

### Expected benefits

| Area | Expected benefit | Implementation evidence |
|---|---|---|
| Attendance Tracking | Structured `P`/`A`/`L` daily records per username | `attendance` table in `gd_hms.sql`, `manage_attendance` in `hosteller_dashboard.py` |
| Outpass Auditing | Clear `Pending`/`Approved`/`Rejected` lifecycle | `outpass_requests` table, `request_outpass` & `approve_outpass` |
| Roster Management | Fast filtering of hostellers by attributes | `filter_hostellers` & `view_hostellers` in `warden_dashboard.py` |

### Limitations and practical considerations

- Database credentials are hardcoded in `app/db_helper.py` rather than loaded from environment variables.
- The `landing/` web simulator operates purely on in-memory mock data and does not persist changes to MySQL.
- `services/database/gd_hms.sql` requires fixing the missing comma on line 60 before executing cleanly in MySQL.

---

## 5. Key Features

### Feature 01 â€” Role-Based Authentication & Registration

**Purpose:** Authenticate users as either `warden` or `hosteller` and register new hosteller accounts.

**Description:** `login.py` verifies credentials against the `users` table using SHA-256 hashing (with a plaintext fallback for legacy entries) and routes users to their respective dashboards. `register.py` provides an 11-field registration form with a `tkcalendar.DateEntry` picker for date of birth.

**How it works:**

1. User launches `homepage.py` and clicks **Get Started Portal** to open `login.py`.
2. User enters username and password (or clicks **Register** to open `register.py`).
3. `login_user()` queries `users` and opens `open_warden_dashboard(username)` or `open_hosteller_dashboard(username)`.

**Technical implementation:** `app/login.py`, `app/register.py`, `hashlib.sha256`, `tkcalendar.DateEntry`, `mysql.connector`.

**User benefit:** Separates student and administrator capabilities while keeping onboarding straightforward.

**Implementation status:** IMPLEMENTED_AND_VERIFIED (via code inspection)

### Feature 02 â€” Hosteller Dashboard

**Purpose:** Provide students with self-service access to their profile, attendance, and outpass requests.

**Description:** `hosteller_dashboard.py` lets authenticated hostellers view their profile details, mark or update daily attendance (`P`, `A`, `L`), submit new outpass requests with start/end dates and reasons, and view or cancel their outpass history.

**How it works:**

1. `open_hosteller_dashboard(hosteller_username)` opens the student portal.
2. Student selects **View Info**, **Manage Attendance**, **Request Outpass**, or **Outpass History**.
3. Actions read from and write to `users`, `attendance`, and `outpass_requests` in `gd_hms`.

**Technical implementation:** `app/hosteller_dashboard.py`, `app/db_helper.py`, `app/gui_helper.py`.

**User benefit:** Eliminates manual paperwork for outpass submissions and attendance tracking.

**Implementation status:** IMPLEMENTED_AND_VERIFIED (via code inspection)

### Feature 03 â€” Warden Dashboard

**Purpose:** Equip hostel wardens with oversight, approval, and reporting tools.

**Description:** `warden_dashboard.py` provides views for all attendance logs, aggregated attendance summaries, pending outpass approvals/rejections, full hosteller listings, dynamic roster filtering, and same-day birthday alerts.

**How it works:**

1. `open_warden_dashboard(username)` opens the warden portal.
2. Warden can inspect attendance, approve/reject pending outpasses (`update_outpass_status`), filter hostellers, or check birthday alerts (`show_birthday_alerts`).

**Technical implementation:** `app/warden_dashboard.py`, `app/db_helper.py`, `app/gui_helper.py`.

**User benefit:** Centralizes daily administrative decisions in one desktop interface.

**Implementation status:** IMPLEMENTED_AND_VERIFIED (via code inspection)

### Feature 04 â€” Interactive Web Presentation Simulator

**Purpose:** Demonstrate Hostelvor's functionality and database schema in any web browser without requiring Python or MySQL.

**Description:** `landing/index.html`, `landing/style.css`, and `landing/app.js` implement a landing page with an interactive Student Panel and Warden Panel backed by client-side mock state.

**How it works:**

1. Open `landing/index.html` in a browser.
2. Switch between **Student Panel** and **Warden Panel** tabs to test attendance, outpass requests, and roster filtering.

**Technical implementation:** HTML5, CSS3, Vanilla JavaScript (`landing/app.js`).

**User benefit:** Enables instant project demonstrations during academic reviews.

**Implementation status:** IMPLEMENTED_AND_VERIFIED (via code inspection)

### Feature inventory

| Feature | Module | Status | Verification evidence |
|---|---|---|---|
| Desktop Homepage | `app/homepage.py` | Implemented | Inspected `show_homepage()` |
| Login & Theme Toggle | `app/login.py` | Implemented | Inspected `login_user()`, `toggle_theme()` |
| Extended Registration | `app/register.py` | Implemented | Inspected `open_extended_registration()` |
| Hosteller Dashboard | `app/hosteller_dashboard.py` | Implemented | Inspected `open_hosteller_dashboard()` |
| Warden Dashboard | `app/warden_dashboard.py` | Implemented | Inspected `open_warden_dashboard()` |
| Web Simulator | `landing/index.html`, `landing/app.js` | Implemented | Inspected HTML & JS state |

### Supporting capabilities

- Shared GUI theming and window centering (`app/gui_helper.py`).
- Centralized MySQL connection error dialog (`app/db_helper.py`).
- Academic review presentation files (`CGB1221_DBMS_Review.pdf`, `CGB1221_DBMS_Review.pptx`).

---

## 6. How It Works

### System execution overview

The desktop application starts from `app/homepage.py`, which initializes the Tkinter root window and presents the main navigation and capabilities grid. Clicking **Get Started Portal** imports `login.py`, which immediately establishes a MySQL connection via `db_helper.get_db_connection()` and opens the login window. Upon authentication, `login.py` destroys the login window and launches either `open_hosteller_dashboard(username)` or `open_warden_dashboard(username)`.

### Primary execution lifecycle

```mermaid
flowchart TD
    A["Launch app/homepage.py"] --> B["Click Get Started Portal"]
    B --> C["Import app/login.py & Connect to MySQL (gd_hms)"]
    C --> D["User Enters Credentials or Registers (register.py)"]
    D --> E["SHA-256 Password Verification against users table"]
    E -->|Role: hosteller| F["open_hosteller_dashboard()"]
    E -->|Role: warden| G["open_warden_dashboard()"]
    F --> H["Attendance / Outpass / Profile Operations"]
    G --> I["Approvals / Summaries / Roster Filters / Birthday Alerts"]
```

### Request processing

1. **Input:** User enters credentials, attendance status, outpass dates/reasons, or filter criteria in Tkinter `Entry` / `DateEntry` widgets.
2. **Validation:** Required fields are checked for non-empty values before database queries execute.
3. **Processing:** Python functions execute parameterized SQL queries (`%s`) via `mysql.connector`.
4. **Persistence:** Changes are committed to the `gd_hms` MySQL database (`db.commit()`).
5. **Response:** Tkinter `messagebox` dialogs or refreshed table/list views display the result.
6. **Error handling:** `db_helper.get_db_connection()` catches `mysql.connector.Error` and displays a diagnostic `messagebox.showerror` dialog.

### Component interaction

- `homepage.py` -> imports `login.py`
- `login.py` -> imports `register.py`, `hosteller_dashboard.py`, `warden_dashboard.py`, `db_helper.py`, `gui_helper.py`
- `hosteller_dashboard.py` & `warden_dashboard.py` -> import `db_helper.py` and `gui_helper.py`
- `landing/index.html` -> loads `style.css` and `app.js` (completely independent of `app/`)

### Data lifecycle

Data enters via `register.py` (new hostellers), `hosteller_dashboard.py` (attendance and outpass requests), and `warden_dashboard.py` (outpass status updates). All persistent records are stored in MySQL tables (`users`, `hostellers`, `attendance`, `outpass_requests`, `warden`).

### Failure handling

If MySQL is not running on `localhost:3306` or `gd_hms` does not exist, `db_helper.get_db_connection()` displays a connection failure popup and exits. Duplicate usernames or emails raise `mysql.connector.IntegrityError`, which is caught and shown as a user-friendly error dialog.

---

## 7. Technology Stack

### Technology overview

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Language | Python | 3.x | Desktop application logic and database queries |
| Desktop GUI | Tkinter | Built-in (Python) | Multi-window desktop user interface |
| Calendar Widget | `tkcalendar` | â€” | `DateEntry` picker for DOB and dates |
| Database | MySQL | â€” | Relational data storage (`gd_hms`) |
| DB Driver | `mysql-connector-python` | â€” | Python-to-MySQL connectivity |
| Web Showcase | HTML5 / CSS3 / JavaScript | â€” | Static interactive simulator (`landing/`) |

### Programming languages

- **Python 3**: Powers all backend modules, GUI windows, password hashing (`hashlib`), and MySQL queries.
- **SQL (MySQL)**: Defines the `gd_hms` database schema in `services/database/gd_hms.sql`.
- **HTML5, CSS3, JavaScript**: Powers the standalone `landing/` presentation landing page and simulator.

### Frontend technologies

- **Desktop**: Tkinter widgets styled via `app/gui_helper.py` (Segoe UI font, Slate/Indigo/Emerald/Rose/Amber color tokens).
- **Web Showcase**: Vanilla HTML/CSS/JS with no external frameworks or build tools.

### Backend technologies

- Python `mysql.connector` with parameterized queries and `hashlib.sha256` for password hashing.

### Database and storage

- MySQL database `gd_hms` with 5 tables: `attendance`, `hostellers`, `outpass_requests`, `users`, and `warden`.

### External integrations

No external third-party APIs or cloud services are used. All data is stored locally in MySQL (for the desktop app) or in-memory JavaScript state (for the web simulator).

### Development and build tools

- Standard Python interpreter (`python`) and a local MySQL server (e.g., XAMPP, WampServer, or local MySQL service).

---

## 8. Application Preview

### Interface overview

The desktop application consists of:
- **Homepage (`homepage.py`)**: Top navigation bar, welcome hero, **Get Started Portal** button, and a 4-card system capabilities grid.
- **Login Portal (`login.py`)**: Username/password form, **Login** and **Register** buttons, and a light/dark theme toggle.
- **Hosteller Dashboard (`hosteller_dashboard.py`)**: Profile viewer, attendance marker, outpass request form, and outpass history.
- **Warden Dashboard (`warden_dashboard.py`)**: Attendance logs, attendance summary, outpass approval queue, hosteller directory, dynamic filters, and birthday alerts.

### Non-visual project preview

The `landing/index.html` landing page can be opened directly in any modern browser to preview and interact with simulated Student and Warden panels.

---

## 9. Getting Started

### Prerequisites

Ensure the following are installed:

| Requirement | Minimum version | Purpose |
|---|---|---|
| Python | 3.x | Run the Tkinter desktop application |
| MySQL Server | 5.7+ / 8.0+ (or XAMPP/WampServer) | Host the `gd_hms` database on `localhost:3306` |
| `mysql-connector-python` | â€” | Connect Python to MySQL |
| `tkcalendar` | â€” | Date picker widget in registration/dashboards |

### Clone the repository

```bash
git clone https://github.com/TheOrionGD/Hostelvor.git
cd Hostelvor
```

### Install dependencies

```bash
pip install mysql-connector-python tkcalendar
```

### Environment configuration

`.env.example` is included in the repository root, but `app/db_helper.py` currently reads database settings directly from `DB_CONFIG`:

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "gd_hms"
}
```

Update `app/db_helper.py` if your local MySQL server uses a different user or password.

### Database setup

1. Start your local MySQL server on port `3306`.
2. Fix the missing trailing comma on line 60 of `services/database/gd_hms.sql` (`created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,`).
3. Import `services/database/gd_hms.sql` into MySQL:

```bash
mysql -u root -p < services/database/gd_hms.sql
```

### Start the development environment

Run the desktop application from the `app/` directory:

```bash
cd backend
python homepage.py
```

To view the interactive web simulator, open `landing/index.html` in your browser.

### Build the application

No build step is required; both the Python desktop app and the static HTML/CSS/JS frontend run directly.

### Run tests

No automated test suite is currently included in the repository.

### Verify installation

When `python homepage.py` runs successfully, the **Hostelvor Management System** window opens. Clicking **Get Started Portal** should open the **Secure Login Portal** without a database connection error dialog.

### Troubleshooting

| Problem | Possible cause | Resolution |
|---|---|---|
| `Database Connection Failure` dialog | MySQL server is stopped or `gd_hms` does not exist | Start MySQL on port `3306` and import `services/database/gd_hms.sql` |
| SQL syntax error on `gd_hms.sql` import | Missing comma after `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` on line 60 | Add `,` at the end of line 60 in `services/database/gd_hms.sql` |
| `ModuleNotFoundError: No module named 'tkcalendar'` | `tkcalendar` is not installed | Run `pip install tkcalendar` |

---

## 10. How to Use

### Initial access

Run `python homepage.py` from `app/` to open the main window, then click **Get Started Portal** to open the login screen.

### Authentication workflow

1. **Register:** Click **Register** on the login window to open `register.py`, fill in all 11 fields, and submit to create a `hosteller` account.
2. **Login:** Enter your username and password and click **Login**.
3. **Routing:** `warden` accounts open `warden_dashboard.py`; `hosteller` accounts open `hosteller_dashboard.py`.

### Main application workflow

1. Launch `homepage.py` and open `login.py`.
2. Authenticate with a valid `users` record.
3. Perform role-specific actions (attendance, outpass requests, approvals, or roster filtering).

### Hosteller Dashboard (`hosteller_dashboard.py`)

**Purpose:** Manage personal attendance and outpass requests.

**Instructions:**
1. View your profile details via **View Info**.
2. Mark or update daily attendance (`P`, `A`, `L`).
3. Submit an outpass request with start date, end date, and reason.
4. Check or cancel requests in **Outpass History**.

### Warden Dashboard (`warden_dashboard.py`)

**Purpose:** Oversee hostel operations and student records.

**Instructions:**
1. Review daily attendance logs and aggregated summaries.
2. Approve or reject pending outpass requests.
3. View or filter the hosteller roster.
4. Check **Birthday Alerts** for students with birthdays matching the current date.

### Role-based operations

| Role | Available actions | Restrictions |
|---|---|---|
| `hosteller` | View own profile, mark attendance, submit/cancel outpass requests | Cannot approve outpasses or view other students' records |
| `warden` | View all attendance, approve/reject outpasses, filter hostellers, view birthday alerts | Requires a `warden` role entry in `users` |

---

## 11. Project Highlights

### Engineering highlights

- **Modular Tkinter Architecture:** Clean separation between `db_helper.py`, `gui_helper.py`, authentication (`login.py`, `register.py`), and role dashboards.
- **Consistent UI Theming:** Centralized color palette and widget styling helpers in `app/gui_helper.py`.
- **Zero-Dependency Web Simulator:** `landing/` replicates the desktop workflows in pure HTML/CSS/JS for effortless demos.

### Important implementation decisions

| Decision | Reason | Technical impact |
|---|---|---|
| Tkinter + MySQL | Standard academic Python stack with no web server overhead | Easy local execution; requires local MySQL |
| SHA-256 with plaintext fallback | Support hashed passwords while remaining compatible with legacy seed data | Simple authentication; salt/bcrypt recommended for production |
| Standalone `landing/` simulator | Allow instant browser-based project presentation | Decoupled from live MySQL data |

---

## 12. Technical Overview

### Project structure

```text
Hostelvor/
â”‚
â”œâ”€â”€ app/
â”‚   â”œâ”€â”€ db_helper.py
â”‚   â”œâ”€â”€ gui_helper.py
â”‚   â”œâ”€â”€ homepage.py
â”‚   â”œâ”€â”€ hosteller_dashboard.py
â”‚   â”œâ”€â”€ login.py
â”‚   â”œâ”€â”€ register.py
â”‚   â””â”€â”€ warden_dashboard.py
â”‚
â”œâ”€â”€ landing/
â”‚   â”œâ”€â”€ assets/
â”‚   â”‚   â”œâ”€â”€ hero.png
â”‚   â”‚   â””â”€â”€ LOGO .png
â”‚   â”œâ”€â”€ app.js
â”‚   â”œâ”€â”€ index.html
â”‚   â””â”€â”€ style.css
â”‚
â”œâ”€â”€ services/
â”‚   â””â”€â”€ database/
â”‚       â””â”€â”€ gd_hms.sql
â”‚
â”œâ”€â”€ .env.example
â”œâ”€â”€ CGB1221_DBMS_Review.pdf
â”œâ”€â”€ CGB1221_DBMS_Review.pptx
â””â”€â”€ LICENSE
```

### Module responsibilities

| Module | Responsibility | Main implementation |
|---|---|---|
| Entry Point | Main landing window & navigation | `app/homepage.py` |
| Auth & Registration | Login, theme toggle, hosteller signup | `app/login.py`, `app/register.py` |
| Hosteller Portal | Student self-service workflows | `app/hosteller_dashboard.py` |
| Warden Portal | Admin oversight, approvals, filtering | `app/warden_dashboard.py` |
| Helpers | DB connection & shared Tkinter styles | `app/db_helper.py`, `app/gui_helper.py` |
| Database Schema | MySQL tables for `gd_hms` | `services/database/gd_hms.sql` |
| Web Showcase | Interactive browser simulator | `landing/index.html`, `landing/app.js` |

### Internal architecture

The desktop app uses direct module imports and shared helper functions. Database queries are executed synchronously on Tkinter button callbacks using `mysql.connector`.

### Important implementation constraints

- `DB_CONFIG` in `app/db_helper.py` is hardcoded to `localhost` / `root` / `gd_hms`.
- `landing/` does not communicate with `app/` or MySQL.

---

## 13. Security and Reliability

### Authentication

`app/login.py` hashes user passwords with `hashlib.sha256` and compares against `users.password`, with a fallback to plaintext comparison for legacy entries.

### Authorization

Role-based routing in `login.py` checks `users.role` (`warden` vs `hosteller`) before opening the corresponding dashboard.

### Input validation

Registration and form handlers check that required fields are non-empty before executing SQL `INSERT`/`UPDATE` statements.

### Secret management

Database credentials are currently stored in `app/db_helper.py` (`DB_CONFIG`). `.env.example` is present as a placeholder.

### Known limitations

- Unsalted SHA-256 and plaintext fallback are not suitable for production security.
- No automated input sanitization beyond parameterized SQL queries (`%s`).

---

## 14. Testing and Deployment

### Testing strategy

Manual testing via the Tkinter desktop UI and the `landing/index.html` interactive simulator. No automated test suite is present.

### Deployment architecture

Intended for local desktop execution (Python 3 + local MySQL server) and static file hosting for `landing/`.

---

## 15. Future Improvements

### Planned technical improvements

1. **Environment-Based Configuration:** Load `DB_CONFIG` from `.env` using `python-dotenv` instead of hardcoding credentials in `db_helper.py`.
2. **Stronger Password Hashing:** Replace unsalted SHA-256 and plaintext fallback with `bcrypt` or `argon2`.
3. **SQL Schema Fix:** Fix the missing comma in `services/database/gd_hms.sql` line 60 and add foreign key constraints.
4. **Automated Tests:** Add unit tests for database helpers and validation logic.

### Lessons Learned

This semester project taught us that developing a complete application requires more than understanding individual programming concepts. It requires combining those concepts into a functional solution that addresses a practical problem.

As a semester course-end DBMS submission (evidenced by `CGB1221_DBMS_Review.pdf`, `CGB1221_DBMS_Review.pptx`, and the KRCT Systems academic footer in `app/homepage.py`), building Hostelvor reinforced:
- **Database Design & Integration:** Structuring `gd_hms` (`users`, `hostellers`, `attendance`, `outpass_requests`, `warden`) and connecting it to a Tkinter desktop GUI via `mysql-connector-python`.
- **Modular Architecture:** Separating database connectivity (`app/db_helper.py`), shared UI styling (`app/gui_helper.py`), authentication (`app/login.py`, `app/register.py`), and role-based dashboards (`app/hosteller_dashboard.py`, `app/warden_dashboard.py`).
- **Demonstrability:** Pairing the core desktop system (`app/`) with a standalone interactive landing showcase (`landing/`) so evaluators can test the Student and Warden workflows without local MySQL setup.

---

## 16. Skills Demonstrated

### Technical skills

| Skill | Application in this project | Evidence |
|---|---|---|
| Python & Tkinter | Multi-window desktop GUI with custom theming | `app/*.py`, `app/gui_helper.py` |
| MySQL & Relational Design | 5-table schema for users, attendance, and outpasses | `services/database/gd_hms.sql` |
| HTML5 / CSS3 / JavaScript | Responsive landing page & interactive state simulator | `landing/index.html`, `landing/app.js` |

### Engineering skills

- Modularizing database access and UI styling into reusable helpers (`db_helper.py`, `gui_helper.py`).
- Implementing role-based workflows for distinct user types (`hosteller` and `warden`).

---

## 17. Author Profile

### Project author

**Godfrey T R (TheOrionGD)**

Designed and developed Hostelvor (including the Python/Tkinter desktop application, MySQL schema, and interactive web presentation) as an academic semester DBMS project.

### Profiles

- GitHub: [https://github.com/TheOrionGD](https://github.com/TheOrionGD)
- LinkedIn: [https://www.linkedin.com/in/theoriongd/](https://www.linkedin.com/in/theoriongd/)

---

## 18. License and Acknowledgements

### License

This project is distributed under the **MIT License**.

See the [LICENSE](LICENSE) file for complete licensing terms.

### Third-party acknowledgements

| Resource | Purpose | Attribution or license |
|---|---|---|
| Python & Tkinter | Desktop application runtime and GUI | Python Software Foundation License |
| `mysql-connector-python` | MySQL database driver | GPL-2.0 with FOSS License Exception |
| `tkcalendar` | Calendar date-picker widget | GPLv3 |

### Final note

Hostelvor is an academic semester DBMS project providing a functional Python/Tkinter/MySQL desktop application alongside a standalone browser-based interactive simulator.

---

<p align="center">
  <sub>Powered by Python Â· Tkinter Â· MySQL Â· HTML/CSS/JS Â· Developed and maintained by <a href="https://github.com/TheOrionGD">TheOrionGD</a></sub>
</p>

<p align="center">
  <sub>Part of TheOrionGD Product Line Â· Hostelvor</sub>
</p>

---

## Academic Course Context

This project was built for the following academic course/milestone:

| Field | Details |
|---|---|
| **Semester** | SEM-4 |
| **Course Code** | `CGB1221` |
| **Course Name** | Database Management Systems |
| **Credits** | 4 |
| **Result / Status** | B+ (Pass) |

---

## 19. Academic Course Mapping

This project was developed as part of the academic coursework undertaken during the Bachelor of Engineering in Computer Science and Engineering.

| Academic Detail | Information |
|---|---|
| Semester | SEM-4 |
| Course Code | CGB1221 |
| Course Name | Database Management Systems |
| Project Directory | Hostelvor |

### Academic Context

Hostelvor directly applies relational database design and SQL querying from **Database Management Systems (`CGB1221`)** through its MySQL `gd_hms` schema (`services/database/gd_hms.sql`), `mysql-connector-python` persistence layer, and role-based Tkinter dashboards for hostellers and wardens.

### Concepts Applied

- Relational Schema Design (MySQL `gd_hms` tables for users, hostellers, attendance logs, outpass requests, and wardens)
- SQL Data Manipulation and Querying (attendance logging `P`/`A`/`L`, outpass status updates, and dynamic roster filtering)
- Role-Based Database Access (separate Hosteller and Warden workflows backed by relational records)
