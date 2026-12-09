# Development Task Tracking — Scholragx

## Status definitions

- **Implemented:** route, component, or storage behavior exists in source.
- **Partially implemented:** core behavior exists but fallback, integration, or verification is incomplete.
- **Unverified:** source exists or configuration is present but execution evidence is unavailable.
- **Planned:** recommended work with no implementation evidence.

## Completed

| ID | Task | Evidence | Status |
|---|---|---|---|
| T-01 | FastAPI application entry point | `backend/app/main.py` | Implemented |
| T-02 | Document upload routes | `backend/app/routers/documents.py` | Implemented |
| T-03 | PDF extraction and chunking | `ml_process.py` | Implemented |
| T-04 | ChromaDB persistence/retrieval | `core/chroma_client.py`, `services/chroma_db.py` | Implemented |
| T-05 | MongoDB metadata integration | `config/database.py` | Implemented; external service unverified |
| T-06 | Chat, streaming chat, history | `chat.py`, `ml_chat.py` | Implemented; end-to-end unverified |
| T-07 | Semantic search | `search.py`, `ml_search.py` | Implemented; end-to-end unverified |
| T-08 | React route shell | `frontend/src/App.tsx` | Implemented |
| T-09 | Vite gateway proxy | `frontend/server.ts`, `vite.config.ts` | Implemented |
| T-10 | Documentation set | Repository root Markdown | Completed |

## In progress / partial

| ID | Task | Gap | Severity |
|---|---|---|---|
| T-11 | AI analysis | Uses real pipeline and placeholder/fallback branches | Medium |
| T-12 | URL ingestion | HTTP extraction and provider dependencies are environment-sensitive | High |
| T-13 | OCR | Requires system binaries in addition to Python packages | High |
| T-14 | Redis/arq | Configuration exists; queue workflow is not demonstrated | Medium |
| T-15 | Frontend API consolidation | Some services/routes use different field names | Medium |

## Unverified

- MongoDB connectivity.
- Redis connectivity.
- Groq and Gemini credentials.
- Hugging Face/local embeddings.
- ChromaDB ingestion and retrieval.
- PDF upload end-to-end.
- URL extraction.
- Streaming chat.
- Frontend build.
- Full pytest suite.
- Production deployment.

## Known defects

- README and older docs previously contained unsupported authentication/billing claims; this task set supersedes those claims.
- `frontend/src/services/api.ts` uses `skip/limit`, while the current backend uses `page/limit`.
- Some test modules reference legacy modules or fields and do not match active routers.
- API-key CRUD does not appear enforced by middleware.
- The `/api/analysis/start` route creates placeholder analysis rather than a real queued job.
- The active upload routes mark document status as completed even when processing falls back or fails.

## Planned

| Priority | Task | Dependency |
|---|---|---|
| High | Resolve/verify backend test suite | Database mocks and route fixtures |
| High | Normalize frontend API field names | Route inventory |
| High | Add real authentication or document route protection if required | Product decision |
| Medium | Add Redis queue worker and health check | Redis service |
| Medium | Add API integration tests | Running dependencies |
| Medium | Remove legacy modules/duplicate routers | Test and import audit |
| Medium | Add deployment configuration | Infrastructure decision |

## Suggested next actions

1. Run backend and frontend builds.
2. Correct stale test and service contracts.
3. Decide whether session isolation is sufficient or authentication is required.
4. Verify MongoDB, Redis, embeddings, and AI providers.
5. Remove or document placeholder branches.

Related: [Acceptance Criteria](ACCEPTANCE_CRITERIA.md), [Known architecture limitations](ARCHITECTURE.md).
