# Security Policy — Anomkorx

> **Related Documentation:** [README](README.md) · [Architecture](ARCHITECTURE.md) · [API Documentation](API_DOCUMENTATION.md)

## 1. Security Architecture Overview

Anomkorx implements:
- **JWT Authentication:** Issued via `POST /token` using `python-jose[cryptography]`.
- **Password Hashing:** Bcrypt hashing via `passlib[bcrypt]`.
- **Role-Based Access Control (RBAC):** `allow_analyst` route guard (`back-end/api/auth_guards.py`) protects `/anomalies`, `/infer`, `/infer/batch`, `/model/status`, and `/incidents`.
- **Environment-Based Secrets:** Configuration loaded from `.env` via `python-dotenv` (`back-end/api/main.py`).

## 2. Known Security Limitations

- Default fallback values in `docker-compose.yml` (`SECRET_KEY`, `JWT_SECRET_KEY`, `DATABASE_URL`) are for local container orchestration only and **must** be overridden before any production deployment.
- No rate limiting is currently enforced on FastAPI routes.

## 3. Reporting a Vulnerability

If you discover a security vulnerability in Anomkorx, please report it responsibly by opening a private security advisory on the [GitHub repository](https://github.com/TheOrionGD/Anomkorx) or contacting the repository maintainer (`TheOrionGD`) directly. Please do not disclose exploitable details publicly until a fix is available.
