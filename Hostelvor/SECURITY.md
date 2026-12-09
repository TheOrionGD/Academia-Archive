# Security Policy — Hostelvor

> **Related Documentation:** [README.md](README.md) · [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)

---

## 1. Supported Versions

Hostelvor is an academic semester project. Security fixes are applied to the `main` branch.

---

## 2. Implemented Security Controls

- **Password Hashing:** `app/login.py` and `app/register.py` hash passwords using `hashlib.sha256`.
- **Parameterized Queries:** SQL queries in `app/` use `%s` parameter placeholders via `mysql.connector`.
- **Role-Based Routing:** `app/login.py` checks `users.role` (`warden` vs `hosteller`) before opening dashboards.

---

## 3. Known Security Limitations

- **Unsalted SHA-256 & Plaintext Fallback:** `app/login.py` includes a plaintext fallback for legacy database entries and uses unsalted SHA-256. For production use, migrate to `bcrypt` or `argon2`.
- **Hardcoded DB Config:** `app/db_helper.py` currently stores `DB_CONFIG` (`localhost`, `root`, `""`, `gd_hms`) in source code rather than reading from `.env`.

---

## 4. Reporting a Vulnerability

If you discover a security issue, please report it privately to the maintainer via GitHub ([https://github.com/TheOrionGD](https://github.com/TheOrionGD)) rather than opening a public issue with exploitable details.
