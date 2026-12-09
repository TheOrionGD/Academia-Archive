# Security Policy — Enticlinx

> **Related Documentation:** [README](Readme.md) · [Architecture](ARCHITECTURE.md) · [API Documentation](API_DOCUMENTATION.md)

## 1. Supported Versions

| Version | Supported |
|---|---|
| `6.4.x` (Current `main`) | Yes |

## 2. Implemented Security Controls

- **Authentication & RBAC:** Session/JWT authentication (`backend/core/session_auth.py`), Firebase integration, and a 7-role permission matrix (`backend/core/roles.py`).
- **Input Validation:** Request validation middleware (`backend/middleware/validation_middleware.py`) and Pydantic models (`backend/models/`).
- **Rate Limiting:** In-memory `RateLimiterMiddleware` (`backend/middleware/rate_limiter.py`, `RATE_LIMIT_RPM=60` in `.env.example`).
- **Secret Management:** Environment variables are loaded from `.env` (templated by `.env.example`) and validated at startup by `backend/core/env.py`. Never commit real credentials.

## 3. Known Security Limitations

- In-memory rate limiting is scoped per-process and does not synchronize across multiple backend worker instances.

## 4. Reporting a Vulnerability

If you discover a security vulnerability, please **do not** open a public GitHub issue. Contact the repository maintainer directly via GitHub (`https://github.com/TheOrionGD`) with a detailed description and steps to reproduce.
