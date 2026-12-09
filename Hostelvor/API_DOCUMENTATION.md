# API & Module Interface Documentation — Hostelvor

> **Related Documentation:** [README.md](README.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)

---

## 1. Overview

Hostelvor is a **desktop Python/Tkinter application** (`app/`) paired with a **static client-side web showcase** (`landing/`). It **does not expose an HTTP/REST API, GraphQL endpoint, or webhooks**.

Instead, this document records the verified **internal Python module interfaces** used by the desktop application to interact with MySQL (`gd_hms`) and render UI workflows.

---

## 2. Database Connection Interface (`app/db_helper.py`)

| Function | Parameters | Returns | Description |
|---|---|---|---|
| `get_db_connection()` | None | `mysql.connector.MySQLConnection` | Connects to `localhost:3306` database `gd_hms` using `DB_CONFIG`; displays a Tkinter error dialog on failure. |

---

## 3. Authentication & Registration Interfaces

### `app/login.py`
| Function | Parameters | Description |
|---|---|---|
| `login_user(username, password, win)` | `str`, `str`, `tk.Tk` | Verifies SHA-256 hash (or legacy plaintext) against `users` and routes to `open_warden_dashboard` or `open_hosteller_dashboard`. |
| `register_user(username, password)` | `str`, `str` | Inserts a basic `hosteller` record into `users` with SHA-256 hashed password. |
| `toggle_theme(root)` | `tk.Tk` | Toggles the login window between light and dark themes. |

### `app/register.py`
| Function | Parameters | Description |
|---|---|---|
| `register_hosteller(data)` | `tuple` (11 fields) | Hashes password with SHA-256 and inserts full hosteller profile into `users`. |
| `open_extended_registration()` | None | Opens the `Toplevel` 11-field registration form. |

---

## 4. Hosteller Dashboard Interfaces (`app/hosteller_dashboard.py`)

| Function | Parameters | Description |
|---|---|---|
| `open_hosteller_dashboard(hosteller_username)` | `str` | Launches the Hosteller portal window. |
| `view_hosteller_info(username)` | `str` | Displays the student's profile from `users`. |
| `manage_attendance(username)` | `str` | Allows marking/updating daily attendance (`P`, `A`, `L`) in `attendance`. |
| `request_outpass(username)` | `str` | Submits a new outpass request (`Pending`) to `outpass_requests`. |
| `view_outpass_history(username)` | `str` | Lists past outpass requests and supports cancellation. |

---

## 5. Warden Dashboard Interfaces (`app/warden_dashboard.py`)

| Function | Parameters | Description |
|---|---|---|
| `open_warden_dashboard(username)` | `str` | Launches the Warden portal window. |
| `view_attendance()` | None | Displays all attendance records. |
| `view_attendance_summary()` | None | Displays aggregated attendance counts. |
| `approve_outpass()` | None | Lists pending outpass requests for review. |
| `update_outpass_status(outpass_id, status, window)` | `int`, `str`, `tk.Toplevel` | Updates `outpass_requests.status` to `Approved` or `Rejected`. |
| `view_hostellers()` | None | Displays the full hosteller directory. |
| `filter_hostellers()` | None | Filters hostellers dynamically by attributes. |
| `show_birthday_alerts()` | None | Displays hostellers whose `DOB` matches today's month and day. |
