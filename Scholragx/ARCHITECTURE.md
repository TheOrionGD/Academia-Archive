# System Architecture — Scholragx

## 1. Architecture overview

Scholragx is a modular client-server application:

- React/Vite frontend.
- Express/TypeScript gateway that proxies `/api` and serves/develops the frontend.
- FastAPI/Python backend.
- MongoDB metadata storage.
- ChromaDB persistent vector storage.
- Optional Redis and ARQ configuration.
- Groq/Gemini/Hugging Face provider integrations.

This is not a verified microservice deployment. The code is a monorepo with a gateway and backend process.

```mermaid
%%{init: {'theme':'base','themeVariables': {'primaryColor':'#C0C0C0','primaryTextColor':'#111827','primaryBorderColor':'#D4AF37','lineColor':'#D4AF37','secondaryColor':'#E5E7EB','tertiaryColor':'#F8FAFC'}}}%%
flowchart LR
    U[Browser] --> V[Vite or Express gateway]
    V -->|/api proxy| F[FastAPI]
    F --> M[(MongoDB)]
    F --> C[(ChromaDB)]
    F --> R[(Redis configured)]
    F --> A[Groq or Gemini]
```

## 2. Frontend architecture

- `App.tsx` declares routes and lazy-loaded pages.
- `AppLayout` supplies the application shell.
- Zustand persists theme, sessions, sidebar, collection, and preferences.
- Axios services communicate with `/api`.
- Express `server.ts` initializes SQLite tables and proxies API traffic.
- Vite proxies `/api` during development.

The Express gateway’s SQLite database is separate from the FastAPI/MongoDB application data.

## 3. Backend modules

- `app/main.py`: lifespan, CORS, router registration, health.
- `app/routers`: HTTP endpoints.
- `app/pipelines`: extraction, chunking, analysis, chat, search.
- `app/services`: embeddings, Chroma operations, cleanup, ingestion.
- `app/config`: MongoDB and Redis connections.
- `app/core`: settings, provider clients, Chroma configuration.

## 4. Request lifecycle

```mermaid
%%{init: {'theme':'base','themeVariables': {'primaryColor':'#C0C0C0','primaryTextColor':'#111827','primaryBorderColor':'#D4AF37','lineColor':'#D4AF37'}}}%%
sequenceDiagram
    participant Browser
    participant Gateway
    participant FastAPI
    participant MongoDB
    participant ChromaDB
    participant AI

    Browser->>Gateway: POST /api/documents/upload
    Gateway->>FastAPI: Proxy request
    FastAPI->>FastAPI: Extract and clean PDF text
    FastAPI->>AI: Optional analysis/vision
    FastAPI->>ChromaDB: Chunk and store embeddings
    FastAPI->>MongoDB: Save document metadata
    FastAPI-->>Gateway: Upload response
    Gateway-->>Browser: JSON
```

## 5. Processing pipeline

1. Receive PDF bytes, URL, or text.
2. Extract text using pypdf, PyMuPDF, OCR, or Gemini Vision fallback.
3. Normalize text and split it with overlap.
4. Generate embeddings locally or through Gemini.
5. Store per-document ChromaDB collections.
6. Generate analysis if text and provider settings allow.
7. Save metadata and analysis in MongoDB.

## 6. Search lifecycle

1. Read `X-Session-ID`.
2. Restrict candidate documents to that session.
3. Generate the query embedding.
4. Retrieve chunks from matching document collections.
5. Enrich results with MongoDB metadata.
6. Sort and paginate results.

## 7. Chat lifecycle

1. Read the session and optional collection/document filters.
2. Select valid session document IDs.
3. Retrieve relevant chunks.
4. Build a RAG prompt.
5. Call the configured provider.
6. Return answer and source metadata.
7. Streaming chat returns SSE `data:` events.

## 8. Session and authorization

The active API is open access. It has no FastAPI login dependency or user middleware. Session ID comes from `X-Session-ID` or `sessionId` query parameter and defaults to `public`.

This is weaker isolation than account authentication and must not be described as authenticated RBAC.

## 9. Deployment architecture

Development:

```text
Browser -> Vite :3033 -> FastAPI :2022
```

An Express gateway can serve/build the frontend and proxy `/api` to FastAPI on `127.0.0.1:2022`.

Production infrastructure, TLS, reverse proxy, managed MongoDB, managed Redis, and container orchestration are not implemented in repository automation.

## 10. Known limitations

- Startup ignores MongoDB and Redis connection failures in separate try blocks.
- Upload routes can return success after partial processing fallback.
- Chat/query payload field names vary across frontend and backend.
- Placeholder analysis/comparison branches exist.
- API-key records are not connected to authentication middleware found in source.
- Redis/arq startup configuration is not backed by a verified worker workflow.

See [Database Schema](DATABASE_SCHEMA.md), [API Documentation](API_DOCUMENTATION.md), and [Security](SECURITY.md).
