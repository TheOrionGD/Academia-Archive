# Feature Acceptance Requirements — Enticlinx

> **Related Documentation:** [README](Readme.md) · [PRD](PRD.md) · [User Flow](USER_FLOW.md) · [Task Tracking](TASK.md)

## 1. Authentication & RBAC (`test_auth.py`, `test_roles.py`, `test_rbac_workflow.py`)

- **Precondition:** User exists in MongoDB (or Firebase) with a valid `Role` from `backend/core/roles.py`.
- **Expected Behaviour:** Authenticated requests succeed only when the user's role includes the required permission; unauthorized requests return HTTP `401`/`403`.
- **Verification Status:** Covered by `backend/tests/test_auth.py`, `test_roles.py`, `test_roles_fixed.py`, and `test_rbac_workflow.py`.

## 2. Clinical Note Submission & Extraction (`test_notes.py`, `test_extraction.py`)

- **Precondition:** Authenticated user with `notes.submit` permission.
- **Expected Behaviour:** Submitting a clinical note persists the record and triggers entity extraction (`services/ai_pipeline.py`), returning structured entities.
- **Verification Status:** Covered by `backend/tests/test_notes.py`, `test_extraction.py`, `test_extraction_pipeline.py`, and `test_jobs_flow.py`.

## 3. ICD-11 Semantic Search (`test_icd_mapping.py`)

- **Precondition:** `backend/icd_index.faiss`, `backend/icd_embeddings.npy`, and `backend/icd11_codes.csv` are loaded.
- **Expected Behaviour:** Querying `routes/icd.py` with a clinical term returns ranked ICD-11 code matches.
- **Verification Status:** Covered by `backend/tests/test_icd_mapping.py`.

## 4. Audit & Integration (`test_auditor.py`, `test_integration_api.py`)

- **Precondition:** User holds `auditor` or `admin` role.
- **Expected Behaviour:** Audit endpoints return recorded system events; end-to-end API flows pass integration checks.
- **Verification Status:** Covered by `backend/tests/test_auditor.py`, `test_integration_api.py`, and `frontend/src/e2e/` (Playwright).
