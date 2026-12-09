# Acceptance Criteria — Hostelvor

> **Related Documentation:** [README.md](README.md) · [PRD.md](PRD.md) · [TASK.md](TASK.md) · [USER_FLOW.md](USER_FLOW.md)

---

## 1. Authentication & Registration (`app/login.py`, `app/register.py`)

- **Preconditions:** MySQL server running on `localhost:3306` with `gd_hms` database imported.
- **Positive Scenarios:**
  - Submitting all 11 fields in `register.py` creates a `hosteller` row in `users` with a SHA-256 hashed password.
  - Logging in with valid `hosteller` credentials opens `hosteller_dashboard.py`.
  - Logging in with valid `warden` credentials opens `warden_dashboard.py`.
- **Negative Scenarios:**
  - Duplicate username or email displays an IntegrityError dialog.
  - Invalid credentials display `Invalid credentials.`
  - Empty registration fields trigger `Please fill in all fields.`
- **Verification Status:** Verified by code inspection; requires local MySQL for live execution.

---

## 2. Hosteller Dashboard (`app/hosteller_dashboard.py`)

- **Preconditions:** Authenticated as a `hosteller`.
- **Testable Criteria:**
  - `view_hosteller_info` displays matching `users` record.
  - `manage_attendance` inserts/updates `attendance` with `P`, `A`, or `L`.
  - `request_outpass` inserts a `Pending` record into `outpass_requests`.
  - `view_outpass_history` displays the user's outpass records.
- **Verification Status:** Verified by code inspection.

---

## 3. Warden Dashboard (`app/warden_dashboard.py`)

- **Preconditions:** Authenticated as a `warden`.
- **Testable Criteria:**
  - `approve_outpass` and `update_outpass_status` update `outpass_requests.status` to `Approved` or `Rejected`.
  - `view_hostellers` and `filter_hostellers` display matching student records.
  - `show_birthday_alerts` matches `DOB` month/day against the current date.
- **Verification Status:** Verified by code inspection.

---

## 4. Landing Showcase (`landing/index.html`, `landing/app.js`)

- **Preconditions:** Modern web browser.
- **Testable Criteria:**
  - Opening `landing/index.html` renders the hero, schema overview, and interactive simulator.
  - Switching between Student Panel and Warden Panel updates the active view without console errors.
- **Verification Status:** Verified by code inspection.
