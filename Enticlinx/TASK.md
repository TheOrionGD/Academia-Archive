# Development Task Tracking — Enticlinx

> **Related Documentation:** [README](Readme.md) · [PRD](PRD.md) · [Acceptance Criteria](ACCEPTANCE_CRITERIA.md) · [Changelog](CHANGELOG.md)

## 1. Completed Tasks

- [x] Core FastAPI application with `lifespan` startup validation (`backend/main.py`).
- [x] 15 modular API route files (`admin`, `analytics`, `audit`, `auth`, `chat`, `dashboard`, `extraction`, `health`, `icd`, `jobs`, `notes`, `settings`, `upload`, `ws`).
- [x] 7-role RBAC permission matrix (`backend/core/roles.py`).
- [x] Local FAISS ICD-11 vector index (`icd_index.faiss`) and embeddings (`icd_embeddings.npy`).
- [x] React 18 + TypeScript + Vite 6 frontend (`frontend/`).
- [x] Backend `pytest` suite (`backend/tests/`) and frontend `vitest` / `playwright` configurations.
- [x] Project-wide rename and consolidation to **Enticlinx** (commit `2cd8a8e`).

## 2. In-Progress / Ongoing Tasks

- [ ] Expand visual documentation with verified UI screenshots under `assets/documentation/screenshots/`.
- [ ] Operational verification of optional external integrations (S3 backups, Sentry, New Relic).

## 3. Pending / Planned Tasks

- [ ] Add automated GitHub Actions CI/CD workflows for `pytest`, `vitest`, and `playwright`.
- [ ] Optional distributed rate-limiting backend (currently in-memory per `backend/main.py`).

## 4. Known Limitations & Technical Debt

- `faiss-cpu` SWIG bindings emit deprecation warnings on Python 3.14+ (suppressed in `backend/pyproject.toml`).
- In-memory rate limiting (`middleware/rate_limiter.py`) does not share state across multiple worker processes.
