# User and System Workflows — Worldekov Ecosphere

The flows below describe UI intent and code paths. Current authentication and authorization are not production-safe; see [SECURITY.md](SECURITY.md).

## Roles and intended permissions

| Role | Intended workflow | Current caveat |
|---|---|---|
| `user` | Household dashboard, goals, devices, reports, history | Login and server role enforcement are incomplete |
| `student` | Challenges, projects, history, digital twin, rewards | Student verification is a client-side check in part of the code |
| `dept` | Review verification items, members, escalations | Endpoint method-level role checks are not uniformly applied |
| `institution` | Manage institution-level reports, departments, and geofences | Data source and persistence vary by route |
| `region` | Review regional institution, household, policy, and request views | Some endpoints use simplified or stub service logic |
| `audit` | Inspect audit-oriented views, model cards, fairness reports | Immutable ledger/fairness certification is not established |
| `mlops` | Inspect model and pipeline status/configuration | Several endpoints return static, empty, or in-memory data |
| `admin` | Inspect platform-level controls and telemetry | Server-side role enforcement must be reviewed |

## Main navigation

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#C0C0C0', 'primaryTextColor': '#414A4C', 'primaryBorderColor': '#C9A227', 'lineColor': '#C9A227', 'secondaryColor': '#D4AF77', 'tertiaryColor': '#F8F6F0', 'background': '#F8F6F0'}}}%%
flowchart TD
    Start["Open application"] --> Root["Root route"]
    Root -->|No client session| Public["Landing / login"]
    Root -->|Client session exists| Role["Role dashboard"]
    Public --> Login["Login or register UI"]
    Login -->|Prototype session created| Role
    Role --> User["Household / student workflows"]
    Role --> Org["Department / institution / region"]
    Role --> Governance["Audit / MLOps / admin"]
    Role --> Shared["Climate / notifications / activity"]

    classDef gold fill:#414A4C,stroke:#C9A227,stroke-width:2px,color:#F8F6F0
    classDef silver fill:#C0C0C0,stroke:#414A4C,color:#414A4C
    classDef accent fill:#D4AF77,stroke:#C9A227,color:#414A4C
    class Start,Root,Role gold
    class Public,Shared silver
    class Login,User,Org,Governance accent
```

## Registration and login journey

1. User opens `/login`.
2. The UI accepts email/password fields, offers registration mode, role selection/inference, and sample persona entry points.
3. Registration checks email/domain rules in client code; sign-in calls a client auth helper.
4. The current helper calls a Next.js login route that creates/loads a user record and constructs a session token without password verification; fallback code can create a local session.
5. Browser storage and the `worldekov_session` cookie are updated, then navigation goes to a role dashboard.

**Status:** UI and session plumbing are implemented. Password verification, secure identity, token integrity in the Next fallback, rate limiting, and server-side role authorization are not established. Do not use real credentials.

## OTP journey

The repository contains client and Spring OTP routes, and a Next.js route that can call Brevo. The Spring `AuthService` currently logs generated OTPs rather than demonstrating a production delivery integration. Implementations differ between services. Do not treat either path as a verified identity flow.

## Onboarding and tenant-request journey

1. A user opens the tenant-request or onboarding page.
2. The client collects institution/domain information.
3. The request may be sent to a Next.js API route or Spring region service.
4. Regional/institution pages expose review actions.

The exact persisted record and authorization behavior varies by path; check [API_DOCUMENTATION.md](API_DOCUMENTATION.md) before integrating.

## Household and student activity journey

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#C0C0C0', 'primaryTextColor': '#414A4C', 'primaryBorderColor': '#C9A227', 'lineColor': '#C9A227', 'secondaryColor': '#D4AF77', 'tertiaryColor': '#F8F6F0', 'background': '#F8F6F0'}}}%%
sequenceDiagram
    participant P as Persona user
    participant UI as Next.js page
    participant API as Next.js API / Spring API
    participant DB as MongoDB or local/sample state
    P->>UI: Open goals, history, challenge, or report
    UI->>API: Read request or form submission
    API->>DB: Optional persistence operation
    DB-->>API: Result (or no configured database)
    API-->>UI: JSON, error, or route-specific fallback
    UI-->>P: Display page state
```

The data source must be checked per feature. Some pages use local or seeded data; no real meter connection is established by this flow.

## Department review journey

1. Department user opens the verification queue.
2. The UI presents sample or backend-provided items.
3. The reviewer may submit an action, reason, or evidence.
4. The API may update a record and return a result.
5. The user sees the updated state if that route is connected to persistence.

Input validation, tenant isolation, and method-level authorization need endpoint-level testing.

## Audit and MLOps journeys

- Audit users can navigate overview, logs, requests, exports, data flow, model cards, and fairness pages.
- MLOps users can navigate models, alerts, experiments, pipelines, schedules, and optimizer pages.
- Backend support ranges from records and proxies to static/empty/in-memory responses. The UI does not itself certify model quality or audit immutability.

## Errors and exceptional paths

- A missing client session can redirect a protected page to login.
- A route may return HTTP errors if input, MongoDB, or a provider fails.
- Some code catches upstream errors and returns fallback/synthetic content.
- Protected FastAPI calls without the internal service header are rejected; the substation router is outside that dependency group.
- Invalid Pydantic requests normally produce FastAPI validation errors.

Users and integrators should distinguish actual service responses from fallback or seeded data.

## Logout and session handling

The client logout action removes browser token/user values, expires the session cookie, and updates React context. No token revocation service is established. Closing Electron or a browser does not necessarily invalidate stored client state.

Related documentation: [README.md](README.md), [API_DOCUMENTATION.md](API_DOCUMENTATION.md), [PRD.md](PRD.md), and [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md).
