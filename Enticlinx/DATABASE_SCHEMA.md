# Database Documentation — Enticlinx

> **Related Documentation:** [README](Readme.md) · [Architecture](ARCHITECTURE.md) · [API Documentation](API_DOCUMENTATION.md)

## 1. Database Technology and Configuration

- **Primary Database:** MongoDB (configured via `VITE_MONGODB_URI` in `.env.example`).
- **Connection Management:** `backend/database/mongodb.py` implements deferred/lazy async connection initialization via `get_async_db()`, avoiding eager startup connection timeouts.
- **Index & Schema Management:** Managed by `backend/database/indexes.py` and `backend/database/validate_collections.py`.

## 2. Core Data Entities & Files

| Entity / Store | Location | Purpose |
|---|---|---|
| **Users & Roles** | MongoDB (`seed_admin.py`, `seed_workflow_users.py`) | Stores user accounts and RBAC roles (`admin`, `doctor`, `nurse`, `auditor`, `coder`, `staff`, `patient`) |
| **Clinical Notes** | MongoDB (`routes/notes.py`) | Stores submitted clinical notes, approval status, and metadata |
| **Extraction Jobs** | MongoDB (`routes/jobs.py`, `routes/extraction.py`) | Tracks asynchronous entity extraction jobs and results |
| **Audit Logs** | MongoDB (`routes/audit.py`) | Records auditable clinical and administrative actions |
| **ICD-11 Reference** | `backend/icd11_codes.csv`, `icd_embeddings.npy`, `icd_index.faiss` | Local static dataset and FAISS vector index for ICD-11 lookup |

## 3. Seeding & Data Lifecycle

- **Seeding:** Initial administrative and workflow users are seeded via `backend/seed_admin.py`, `backend/seed_workflow_users.py`, and `backend/database/seeder.py`.
- **Validation:** Collection schemas and integrity are validated via `backend/database/validate_collections.py`.
