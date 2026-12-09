# Product Requirements Document (PRD) — Enticlinx

> **Related Documentation:** [README](Readme.md) · [Architecture](ARCHITECTURE.md) · [Tech Stack](TECH_STACK.md) · [User Flow](USER_FLOW.md) · [Acceptance Criteria](ACCEPTANCE_CRITERIA.md)

## 1. Product Overview and Vision

**Enticlinx** (`v6.4.7` in `frontend/package.json`) is a full-stack clinical AI and data platform designed to transform unstructured clinical notes into structured medical entities and standardized ICD-11 codes, governed by role-based access control (RBAC) and auditable workflows.

**Vision:** Provide clinical teams, medical coders, and auditors with a unified, fast, and verifiable workspace that combines local semantic vector search (FAISS) with AI-assisted entity extraction and human-in-the-loop review.

## 2. Problem Statement and Objectives

### Problem Statement
Clinical documentation is predominantly unstructured free text. Translating clinical narratives into standardized ICD-11 codes manually is slow, error-prone, and difficult to audit across multiple healthcare roles.

### Objectives
1. **Semantic ICD-11 Lookup:** Enable sub-second local vector similarity search over `backend/icd11_codes.csv` using `backend/icd_index.faiss` and `backend/icd_embeddings.npy`.
2. **Clinical Entity Extraction:** Automate entity extraction from clinical notes and uploaded files via `backend/services/ai_pipeline.py` and `backend/ML_core/`.
3. **Role-Based Governance:** Enforce strict permission boundaries across 7 roles (`admin`, `doctor`, `nurse`, `auditor`, `coder`, `staff`, `patient`) defined in `backend/core/roles.py`.
4. **Real-Time & Auditable Operations:** Provide WebSocket updates (`backend/routes/ws.py`), structured audit logs (`backend/routes/audit.py`), and Prometheus metrics (`/metrics`).

## 3. Target Users and Personas

| Persona / Role | Primary Goal | Key Permissions (`backend/core/roles.py`) |
|---|---|---|
| **Admin** | Manage users, roles, system settings, and compliance | `system.manage`, `roles.administer`, `users.create`, `users.delete`, `audit.view_all` |
| **Doctor** | Review extracted entities, approve/reject clinical notes, validate ICD codes | `notes.view`, `notes.approve`, `notes.reject`, `entity.review`, `icd.validate` |
| **Nurse** | Submit clinical notes, update patient metadata, use clinical chat | `notes.submit`, `notes.view`, `patient.metadata.edit`, `chat.use` |
| **Auditor** | Inspect audit trails and review clinical/coding compliance | `audit.view_all`, `audit.review`, `notes.view_all` |
| **Coder / Staff / Patient** | Scoped access to coding, operational support, or personal views | Scoped per `PERMISSIONS` matrix in `backend/core/roles.py` |

## 4. Functional Requirements

| ID | Requirement | Status |
|---|---|---|
| **FR-01** | Authenticate users via JWT/session and Firebase | Implemented (`backend/routes/auth.py`) |
| **FR-02** | Enforce 7-role RBAC permission matrix on API routes | Implemented (`backend/core/roles.py`) |
| **FR-03** | Submit, view, approve, and reject clinical notes | Implemented (`backend/routes/notes.py`) |
| **FR-04** | Extract clinical entities from text and uploaded files | Implemented (`backend/routes/extraction.py`, `upload.py`) |
| **FR-05** | Perform semantic ICD-11 code search using FAISS | Implemented (`backend/routes/icd.py`) |
| **FR-06** | Track background extraction jobs and push WebSocket updates | Implemented (`backend/routes/jobs.py`, `ws.py`) |
| **FR-07** | Provide analytics, dashboard summaries, and audit logs | Implemented (`analytics.py`, `dashboard.py`, `audit.py`) |

## 5. Non-Functional Requirements

- **Security:** Input validation (`middleware/validation_middleware.py`), in-memory rate limiting (`middleware/rate_limiter.py`), request ID tracing (`middleware/request_id.py`), and environment validation (`core/env.py`).
- **Reliability:** Deferred MongoDB initialization in `backend/main.py` to prevent startup timeouts.
- **Observability:** Structured logging via `structlog` and Prometheus metrics at `/metrics` (`monitoring/prometheus.yml`).

## 6. Product Scope and Limitations

- **In Scope:** Web-based clinical AI workspace (React 18 + FastAPI), local FAISS ICD-11 search, MongoDB persistence, RBAC, and Prometheus metrics.
- **Out of Scope / Limitations:** Native mobile apps; distributed Redis caching (explicitly removed in `backend/main.py` in favor of in-memory rate limiting).
