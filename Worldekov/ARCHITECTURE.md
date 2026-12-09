# System Architecture — Worldekov Ecosphere

## Overview

The current worktree contains three principal service components:

1. **Web client:** Next.js App Router application, server-side route handlers, and browser UI under `WorldekovCLIENT/`.
2. **API gateway:** Java 17 / Spring Boot service under `WorldekovServices/sb-gateway/`.
3. **ML gateway:** Python 3.11 / FastAPI service under `WorldekovServices/ml-gateway/`.

Electron and Capacitor projects act as wrappers around a web URL. The separate `WorldekovReactClient/` referenced by the Pages workflow is absent from the current worktree.

## Architecture style and decisions

The repository follows a service-separated, HTTP-oriented structure rather than a single process. Next.js handles UI and some server API routes; Spring Boot exposes domain APIs and proxies selected ML requests; FastAPI contains analytical/document-processing endpoints. MongoDB is used by selected client and Spring paths.

This division is present in source. It does not imply that all components are deployed together or that every screen uses the gateways.

## Component diagram

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#C0C0C0', 'primaryTextColor': '#414A4C', 'primaryBorderColor': '#C9A227', 'lineColor': '#C9A227', 'secondaryColor': '#D4AF77', 'tertiaryColor': '#F8F6F0', 'background': '#F8F6F0'}}}%%
flowchart LR
    Browser["Browser / Next.js UI"]
    Electron["Electron shell"]
    Android["Capacitor Android shell"]
    Next["Next.js pages and route handlers"]
    Spring["Spring Boot gateway"]
    ML["FastAPI ML gateway"]
    Mongo[("MongoDB")]
    External["Optional external APIs"]

    Browser --> Next
    Electron --> Next
    Android --> Next
    Next --> Mongo
    Next --> External
    Browser --> Spring
    Next --> Spring
    Spring --> Mongo
    Spring --> ML
    ML --> Models["Forecast / anomaly /\noptimization / OCR code"]

    classDef gold fill:#414A4C,stroke:#C9A227,stroke-width:2px,color:#F8F6F0
    classDef silver fill:#C0C0C0,stroke:#414A4C,stroke-width:1px,color:#414A4C
    classDef highlight fill:#D4AF77,stroke:#C9A227,stroke-width:2px,color:#414A4C
    class Browser,Electron,Android,Next,Spring,ML gold
    class Mongo silver
    class External,Models highlight
```

## Frontend architecture

`WorldekovCLIENT/app/` contains public, role-specific, and utility pages plus Next.js API routes. Shared React components are in `components/`; contexts, data, API helpers, and service code are in `context/` and `lib/`. The `middleware.ts` checks a browser session cookie for selected page prefixes, but explicitly skips `/api` routes. It is not a replacement for API authorization.

The client API helper targets `NEXT_PUBLIC_GATEWAY_URL` (with a source fallback) and can attach a browser-stored bearer token. Some API routes instead connect to MongoDB or external services directly.

## Backend architecture

### Spring Boot gateway

Java packages separate admin, audit, auth, common, department, institution, MLOps, region, student, tenant privacy, and household/user concerns. Controllers are under `/api/v1`; repositories use Spring Data MongoDB. `ProxyService` forwards selected HTTP requests to the configured ML service and attaches an internal service header.

Spring Security is stateless and uses a JWT filter. A set of auth routes is public, most other routes require authentication, and method-level role checks are selective. Password login is not verified, so this must not be treated as a secure production identity system.

### FastAPI ML gateway

`app/main.py` creates the FastAPI application and mounts routers under `/api/v1`; it also exposes `/health`. Protected routers use a shared internal-service-key dependency. The substation router is mounted outside that protected group. Some endpoint logic is implemented; other MLOps/LLM behavior is static, empty, in-memory, or incomplete.

## Service and module responsibilities

| Module | Responsibility | Main location |
|---|---|---|
| Next.js UI and route handlers | Persona pages, client/server API operations | `WorldekovCLIENT/app/` |
| Shared client modules | UI components, contexts, API and data helpers | `WorldekovCLIENT/components/`, `context/`, `lib/` |
| Spring gateway | Domain HTTP API, auth/security configuration, Mongo persistence, ML proxy | `WorldekovServices/sb-gateway/src/main/java/` |
| FastAPI gateway | Forecast, anomaly, optimization, OCR, MLOps, and related routes | `WorldekovServices/ml-gateway/app/` |
| Desktop/mobile wrappers | Load the web client in platform shells | `WorldekovCLIENT/electron/`, `android/`, `capacitor.config.ts` |

## Request-response lifecycle

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#C0C0C0', 'primaryTextColor': '#414A4C', 'primaryBorderColor': '#C9A227', 'lineColor': '#C9A227', 'secondaryColor': '#D4AF77', 'tertiaryColor': '#F8F6F0', 'background': '#F8F6F0'}}}%%
sequenceDiagram
    participant U as User
    participant N as Next.js
    participant S as Spring gateway
    participant D as MongoDB
    participant M as FastAPI

    U->>N: Open page / submit action
    alt Next.js route handler
        N->>D: Optional direct database operation
        D-->>N: Record or connection result
    else Gateway API request
        N->>S: HTTP request (optional bearer token)
        S->>S: Security filter and controller
        alt Persistence operation
            S->>D: Repository call
            D-->>S: Domain result
        else ML proxy operation
            S->>M: HTTP request + internal service header
            M-->>S: JSON result or error
        end
        S-->>N: HTTP response
    end
    N-->>U: Render response
```

Fallback behavior varies; the diagram does not imply that every path uses persistence or a live ML model.

## Data flow and storage

MongoDB records are written/read through the Node driver in selected Next.js routes and through Java repositories. Collection/entity details are documented in [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md). Some FastAPI state is in-memory; substation telemetry uses code-defined readings with jitter; selected client code returns fallback content. There is no single schema/migration layer.

## Authentication and authorization flow

The intended Spring flow is bearer token → JWT filter → `CustomUserDetails` → Spring Security context → controller/method checks. The client also stores tokens and a session cookie and uses middleware for page navigation. Current client and Spring login paths do not establish password verification, and the Next middleware excludes API routes. Role/tenant checks therefore require remediation and endpoint-specific verification; see [SECURITY.md](SECURITY.md).

## Deployment architecture

The Spring service has a Dockerfile exposing port 8080. The client declares Next standalone output and Electron/Capacitor packaging. The ML service has no Dockerfile in the current worktree. A GitHub Pages workflow targets the absent legacy Vite-client directory. Render URLs in source are configuration defaults, not verified deployment evidence.

## Known architectural limitations

- No root service orchestrator or complete deployment definition was found.
- Client, gateway, and ML service environment variable conventions are inconsistent.
- Authentication, role enforcement, and tenant isolation are not production-verified.
- Some endpoints are static, mock, or in-memory.
- Python source imports `pandas` and `numpy`, absent as direct dependencies.
- No service contract test suite was found.

See [README.md](README.md), [TECH_STACK.md](TECH_STACK.md), [API_DOCUMENTATION.md](API_DOCUMENTATION.md), and [TASK.md](TASK.md).
