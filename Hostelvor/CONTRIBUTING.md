# Contributing to Hostelvor

Thank you for your interest in contributing to **Hostelvor**!

> **Related Documentation:** [README.md](README.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [TASK.md](TASK.md)

---

## 1. Prerequisites

- Python 3.x
- MySQL Server (local, port `3306`)
- `pip install mysql-connector-python tkcalendar`

---

## 2. Development Setup

```bash
git clone https://github.com/TheOrionGD/Hostelvor.git
cd Hostelvor
pip install mysql-connector-python tkcalendar
```

Import `services/database/gd_hms.sql` into your local MySQL server (note: ensure line 60 in `users` has a trailing comma before `PRIMARY KEY (user_id)`), then run:

```bash
cd app
python homepage.py
```

---

## 3. Workflow & Standards

1. Fork the repository and create a feature branch (e.g., `fix/sql-schema-comma` or `feat/env-config`).
2. Follow PEP 8 style for Python files in `app/`.
3. Keep commit messages clear and concise.
4. Update relevant documentation (`README.md`, `TASK.md`, `CHANGELOG.md`) when changing features or schema.
5. Open a Pull Request describing the change and how it was verified.
