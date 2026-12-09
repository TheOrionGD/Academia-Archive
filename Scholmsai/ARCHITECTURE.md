# System Architecture

## Overview

Scholmsai is a browser-rendered React application with an optional Express REST API and MongoDB persistence. It also has direct browser integrations with Google Gemini.

## Architecture style

The implementation is a small client-server application. React owns UI state and orchestration. `dataService.ts` acts as a persistence adapter. Express exposes CRUD routes. Mongoose models document MongoDB entities.

## Mermaid architecture

```mermaid
flowchart LR
    U["Student / Instructor / Admin"] --> UI["React 19 UI"]
    UI --> APP["App shared state"]
    APP --> DS["dataService adapter"]
    DS -->|3-second fetch| API["Express REST API"]
    DS -->|fallback| LS["Browser localStorage"]
    API --> DB["MongoDB via Mongoose"]
    UI --> GEM["Google GenAI SDK"]

    classDef gold fill:#414A4C,stroke:#C9A227,color:#C0C0C0
    classDef silver fill:#414A4C,stroke:#C0C0C0,color:#FFFFFF
    class UI,APP gold
    class API,DB,GEM,LS silver
```

## Frontend architecture

- `index.tsx` mounts `App`.
- `App.tsx` loads data, holds shared state, performs callback mutations, and renders role dashboards.
- Dashboard components derive role-specific views.
- `types.ts` contains shared interfaces and the `Role` enum.
- `dataService.ts` chooses API or local-storage persistence.
- `geminiService.ts` and `liveService.ts` call Google GenAI.

## Backend architecture

- `server/server.js` loads environment variables, creates Express middleware, connects MongoDB, and registers routes.
- `server/models.js` declares Mongoose schemas.
- Routes directly access Mongoose models without a separate controller or repository layer.

## Request lifecycle

```mermaid
sequenceDiagram
    participant UI as React
    participant DS as dataService
    participant API as Express
    participant DB as MongoDB

    UI->>DS: Mutation or fetch
    DS->>API: HTTP JSON request
    API->>DB: Mongoose operation
    alt Database connected
        DB-->>API: Data or error
        API-->>DS: JSON response
        DS-->>UI: Updated state/data
    else API unavailable or timeout
        DS-->>UI: Browser localStorage fallback
    end
```

## Data flow

1. Startup requests `GET /api/init`.
2. If MongoDB is empty and connected, the frontend posts initial seed data.
3. React state receives users, courses, progress, and chat sessions.
4. Mutations update React state and persist through API or local storage.
5. Gemini operations process frontend data and return text or structured JSON.

## Authentication and authorization

Authentication is local demo logic in `LoginScreen.tsx`. The selected user ID is stored in `localStorage`. Express does not validate identity or role on routes.

## Communication

- Frontend/API: REST and JSON at `http://127.0.0.1:5000/api`.
- API/database: Mongoose.
- Frontend/AI: Browser `@google/genai`.
- Frontend/browser audio: Web Audio and `MediaDevices`.

## Deployment architecture

The expected local deployment runs Vite on port 3000 and Express on port 5000. MongoDB may be local or remote. No container or cloud architecture is configured.

## Known limitations

- Fixed API base URL.
- No controller/service/repository separation.
- No server authentication.
- No migration framework.
- No test or CI/CD architecture.
- Gemini key use occurs in browser code.
