# Product Requirements Document — Worldekov Ecosphere

This document separates product intent from code that is present in the repository. It is not a claim that every requirement is complete or production-ready.

## Product overview and vision

Worldekov Ecosphere is a sustainability decision-support prototype with web workflows for household, student, department, institution, regional, audit, MLOps, and platform-administration personas. The codebase contains a Next.js client, a Spring Boot API gateway, and a FastAPI service with selected analytical endpoints.

**Vision:** Explore a shared application surface for sustainability participation, review, operational data, and analytical assistance across household and institutional contexts.

**Current product state:** Prototype. Code presence, configured dependencies, screenshots, and seeded records are not proof of operational integration, data accuracy, or production readiness.

## Problem statement and objectives

Sustainability activities and operational information can be split across different audiences and processes. The product explores a common set of workflows and role-oriented views.

Objectives:

1. Provide user-facing sustainability dashboards and activity pages.
2. Represent institutional review, reporting, and governance workflows.
3. Offer experimental forecast, anomaly, optimization, OCR, and AI-assisted paths.
4. Separate the web client, domain API, and analytical service into maintainable components.
5. Make the current implementation state and its limitations explicit.

## Target users and personas

| Persona | Intended need | Existing route family |
|---|---|---|
| Household user (`user`) | Personal goals, activity, devices, reports | `/user/*`, `/household-dashboard` |
| Student (`student`) | Challenges, campus activity, projects, rewards | `/student/*` |
| Department moderator (`dept`) | Review submissions and department workflows | `/dept/*` |
| Institution administrator (`institution`) | Institution reports, settings, departments | `/institution/*` |
| Regional administrator (`region`) | Regional oversight and institutions | `/region/*` |
| Auditor (`audit`) | Audit-oriented views and exports | `/audit/*` |
| MLOps operator (`mlops`) | Model and pipeline-oriented views | `/mlops/*` |
| Platform administrator (`admin`) | Platform settings and governance pages | `/admin/*` |

These are application personas. Their existence does not establish that authorization is enforced correctly.

## Functional requirements and status

Status definitions: **Implemented** means source logic is present; **Partially implemented** means only some paths or layers are present; **Unverified** means the repository does not establish successful end-to-end operation; **Planned** means desired work not evidenced as implemented.

| ID | Requirement | Status and evidence |
|---|---|---|
| FR-01 | Render role-oriented sustainability and administration pages. | **Implemented in UI; unverified at runtime.** App Router pages exist under `WorldekovCLIENT/app/`. |
| FR-02 | Submit and review user/student activity. | **Partially implemented.** Client pages, API handlers, and Spring endpoints exist; persistence varies. |
| FR-03 | Store user and domain records in MongoDB. | **Partially implemented.** Node and Spring Mongo access exist; no central migration/schema system was found. |
| FR-04 | Provide activity forecasts and anomaly analysis. | **Implemented as experimental endpoint code; unverified.** FastAPI endpoint modules exist; accuracy is not established. |
| FR-05 | Rank candidate actions using weighted optimization. | **Implemented as endpoint code; unverified.** OR-Tools/SCIP code exists; decision quality is not validated. |
| FR-06 | Extract text from images and classify sustainability actions. | **Partially implemented.** OCR/provider code and fallback behavior exist; results need review. |
| FR-07 | Provide governance and MLOps views. | **Partially implemented.** Pages/controllers exist; some service paths return static, empty, or in-memory data. |
| FR-08 | Protect real users and tenant data with secure authentication and authorization. | **Not met.** Current login paths do not verify passwords consistently; role/tenant enforcement is incomplete. |
| FR-09 | Provide a reproducible test and deployment process. | **Not met/unverified.** No project test files were found; existing Pages workflow points to a missing client directory. |
| FR-10 | Supply verifiable provenance for real-world energy/carbon values. | **Planned.** The current repository does not establish trusted meter integrations or validated calculation provenance. |

See [Acceptance Criteria](ACCEPTANCE_CRITERIA.md) for testable checks and verification state.

## Non-functional requirements

| ID | Requirement | Current state |
|---|---|---|
| NFR-01 Security | No real account or sensitive data may rely on demo authentication. | Not met; see [SECURITY.md](SECURITY.md). |
| NFR-02 Data integrity | Seed and operational writes must not silently overwrite protected data. | Not met; the client seed route resets collections by default. |
| NFR-03 Reliability | Service failures must be distinguishable from real analytical results. | Partially met; some paths have fallbacks that can return synthetic content. |
| NFR-04 Maintainability | Service contracts and environment configuration should be documented consistently. | Partially met; this documentation records known inconsistencies. |
| NFR-05 Accessibility | Controls, contrast, keyboard use, and assistive-technology behavior should be validated. | Unverified; a contrast-audit script exists, but no complete audit evidence was found. |
| NFR-06 Portability | Components should build in their documented runtimes. | Configured, not verified by this document update. |
| NFR-07 Privacy | Personal and tenant data should be scoped, retained, and exposed according to policy. | Unverified; do not use production data. |

## User stories and use cases

- As a household user, I want to review my activity and goals so I can explore sustainability tracking.
- As a student, I want to submit or review challenge activity so campus participation can be represented.
- As a department moderator, I want to review submitted items and provide a decision.
- As an institution or regional administrator, I want to inspect aggregated organizational views.
- As an auditor, I want to inspect audit-oriented records and export configuration.
- As an MLOps operator, I want to inspect model-related screens and experimental endpoint responses.
- As a developer, I want each service's configuration and limitations documented before attempting local integration.

## Scope and limitations

**Included:** Next.js client; Spring Boot gateway; FastAPI ML service; MongoDB integrations in selected paths; Electron and Capacitor configuration; repository-provided screenshots.

**Partially included:** Persistence, authentication, authorization, AI-provider calls, audit/MLOps operations, mobile/desktop packaging, external-service integration.

**Not established:** Production authentication, live IoT control, validated environmental measurements, model quality, complete tenant isolation, service-level objectives, operational backups, and complete test coverage.

## Dependencies and constraints

- Client: Node.js/npm and `WorldekovCLIENT/package-lock.json`.
- Java gateway: Java 17 and Maven Wrapper.
- ML service: Python 3.11, `pyproject.toml`, `requirements.txt`, and `uv.lock`.
- Persistent workflows: operator-configured MongoDB.
- OCR: Tesseract executable for the FastAPI path.
- Optional services: configured LLM, email, weather, and ML service endpoints.
- `pandas` and `numpy` are imported by Python endpoint code but not directly declared in the current Python dependency files.
- The repository's Pages workflow targets `WorldekovReactClient/`, which is absent from the current worktree.

See [TECH_STACK.md](TECH_STACK.md), [ARCHITECTURE.md](ARCHITECTURE.md), and [.env.example](.env.example).

## Success criteria

The product goals are considered met only when:

1. Persona pages use clearly identified, authorized data sources.
2. Every write path validates input and enforces tenant/role boundaries server-side.
3. Analytical outputs identify their source and uncertainty and pass documented validation.
4. External-service failure is visible and cannot be mistaken for real success.
5. Build, automated tests, service contracts, and deployment checks run reproducibly.
6. Accessibility, privacy, and security acceptance checks pass.

**Current result:** These criteria are not currently verified; several are explicitly unmet. Consult [TASK.md](TASK.md) for prioritized follow-up.
