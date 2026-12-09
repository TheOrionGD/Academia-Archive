# User Journey Documentation — Enticlinx

> **Related Documentation:** [README](Readme.md) · [PRD](PRD.md) · [API Documentation](API_DOCUMENTATION.md) · [Acceptance Criteria](ACCEPTANCE_CRITERIA.md)

## 1. User Roles and Permissions (`backend/core/roles.py`)

Enticlinx enforces 7 distinct roles: `admin`, `doctor`, `nurse`, `auditor`, `coder`, `staff`, and `patient`.

## 2. Core Clinical & Coding Journey

```mermaid
flowchart TD
    classDef ui fill:#F8F6F0,stroke:#C0C0C0,stroke-width:2px,color:#414A4C
    classDef core fill:#414A4C,stroke:#D4AF77,stroke-width:2px,color:#F8F6F0

    A["Login (auth.py / Firebase)"]:::ui --> B["Role-Based Dashboard"]:::ui
    B --> C["Submit Clinical Note / Upload"]:::ui
    C --> D["AI Entity Extraction (extraction.py)"]:::core
    D --> E["FAISS ICD-11 Mapping (icd.py)"]:::core
    E --> F["Doctor / Coder Review & Approval"]:::ui
    F --> G["Audit Log Recorded (audit.py)"]:::core
```

## 3. Role-Specific Workflows

- **Nurse:** Submits clinical notes (`notes.submit`), edits patient metadata (`patient.metadata.edit`), and uses clinical chat (`chat.use`).
- **Doctor:** Reviews extracted entities (`entity.review`), approves or rejects notes (`notes.approve`, `notes.reject`), and validates ICD-11 codes (`icd.validate`).
- **Auditor:** Views all notes (`notes.view_all`) and reviews audit trails (`audit.view_all`, `audit.review`).
- **Admin:** Manages users (`users.create`, `users.delete`), administers roles (`roles.administer`), and monitors system analytics (`analytics.view`).
