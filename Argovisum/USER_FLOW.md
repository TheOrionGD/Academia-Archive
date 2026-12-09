# User & System Workflows — Argovisum

## 1. Learner Onboarding & Study Flow

```mermaid
flowchart TD
    Start([Open Argovisum App]) --> Auth{Authenticated?}
    Auth -->|No| Login[Register / Login via /api/auth]
    Login --> Onboard[Set Enrolled Domains & Daily Goal]
    Auth -->|Yes| Catalog[Browse Algorithms]
    Onboard --> Catalog
    Catalog --> Mode{Select Mode}
    Mode -->|3D/AR| AR[ARVisualizerScreen + SceneView]
    Mode -->|Trace| Tracer[CodeTracerScreen]
    Mode -->|Compare| Compare[AlgorithmComparisonScreen]
    Mode -->|Sandbox| Sandbox[CodeSandboxScreen]
    AR --> Quiz[Take Algorithm Quiz]
    Tracer --> Quiz
    Quiz --> Submit[POST /api/quizzes/submit]
    Submit --> Summary[SessionSummaryScreen + Room Cache]
    Summary --> Sync[SessionSyncWorker -> POST /api/user/sessions]
```

## 2. Error & Offline Recovery

- **Offline Mode**: Room (`AppDatabase`) stores `UserEntity`, `BadgeEntity`, and `SessionEntity` locally; `SessionSyncWorker` syncs pending sessions when connectivity is available.
- **Invalid/Expired JWT**: Backend returns `401 Unauthorized`; client clears/refreshes token via `TokenManager.kt` and prompts re-authentication.
