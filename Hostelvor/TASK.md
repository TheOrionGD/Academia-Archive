# Development Task Tracking — Hostelvor

> **Related Documentation:** [README.md](README.md) · [PRD.md](PRD.md) · [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md)

---

## 1. Completed Tasks

- [x] Implement desktop homepage (`app/homepage.py`).
- [x] Implement login portal with light/dark theme toggle and role routing (`app/login.py`).
- [x] Implement extended hosteller registration with `DateEntry` (`app/register.py`).
- [x] Implement hosteller dashboard (`app/hosteller_dashboard.py`).
- [x] Implement warden dashboard (`app/warden_dashboard.py`).
- [x] Implement shared DB and GUI helpers (`app/db_helper.py`, `app/gui_helper.py`).
- [x] Create MySQL schema (`services/database/gd_hms.sql`).
- [x] Build interactive web showcase (`landing/index.html`, `landing/style.css`, `landing/app.js`).
- [x] Rename project to **Hostelvor** and organize directories (`app/`, `landing/`, `services/`).

---

## 2. In-Progress / Partially Implemented Tasks

- [ ] Fix syntax error in `services/database/gd_hms.sql` (missing comma on line 60 before `PRIMARY KEY (user_id)`).
- [ ] Wire `.env` configuration into `app/db_helper.py` (currently hardcoded `DB_CONFIG`).

---

## 3. Pending Tasks

- [ ] Add `requirements.txt` for Python dependencies (`mysql-connector-python`, `tkcalendar`).
- [ ] Add automated unit and integration tests.
- [ ] Upgrade password hashing from unsalted SHA-256 to `bcrypt` or `argon2`.

---

## 4. Known Bugs and Defects

| ID | Description | Severity | Location |
|---|---|---|---|
| BUG-01 | Missing trailing comma on line 60 of `users` table definition | High | `services/database/gd_hms.sql#L60` |
| BUG-02 | Duplicate function definitions (`request_outpass`, `view_outpass_history`) | Medium | `app/hosteller_dashboard.py` |

---

## 5. Technical Debt

- Hardcoded database credentials in `app/db_helper.py`.
- Plaintext password fallback in `app/login.py`.
- Separate theme dictionary in `app/login.py` instead of using `app/gui_helper.py`.

---

## 6. Feature-Wise Implementation Status

| Feature | Status | Evidence |
|---|---|---|
| Homepage & Navigation | Implemented | `app/homepage.py` |
| Login & Registration | Implemented | `app/login.py`, `app/register.py` |
| Hosteller Dashboard | Implemented | `app/hosteller_dashboard.py` |
| Warden Dashboard | Implemented | `app/warden_dashboard.py` |
| Landing Simulator | Implemented | `landing/index.html`, `landing/app.js` |

---

## 7. Suggested Next Actions

1. Fix line 60 in `services/database/gd_hms.sql`.
2. Remove duplicate function definitions in `app/hosteller_dashboard.py`.
3. Add `requirements.txt` and `python-dotenv` support in `app/db_helper.py`.
