# Product Requirements Document — Scholragx

## 1. Product overview

Scholragx is a semester course-end, full-stack application that helps users process academic PDFs and text sources, inspect generated summaries and insights, search document content semantically, and chat over session-owned documents.

The application has no active account/login implementation in the FastAPI route set. Isolation is session-based through `X-Session-ID`; “public” is the fallback session.

## 2. Problem statement

Researchers and students need a faster way to extract text, identify broad themes, and locate relevant passages across uploaded documents. Scholragx addresses this with ingestion, chunking, embeddings, retrieval, analysis, and chat.

## 3. Objectives

- Accept PDF, URL, and pasted-text sources.
- Preserve source metadata and session association.
- Extract text with a multi-stage fallback.
- Chunk text and store embeddings in per-document ChromaDB collections.
- Provide semantic search and document-grounded chat.
- Display document analytics, collections, search results, chat, and comparison views.
- Allow users to delete documents and associated session data.

## 4. Target users

- **Student researcher:** uploads papers and asks focused questions.
- **Academic researcher:** compares methodology and findings.
- **Educator:** reviews material and generated summaries.
- **Course evaluator:** inspects implemented features and test evidence.

## 5. Functional requirements

| Requirement | Status | Evidence |
|---|---|---|
| PDF upload and text extraction | Implemented | `backend/app/routers/documents.py`, `backend/app/pipelines/ml_process.py` |
| URL ingestion | Implemented with external dependency | `upload-url` route and ingestion service |
| Pasted-text ingestion | Implemented | `upload-text` route |
| Document listing and metadata | Implemented | MongoDB `documents` collection |
| Document download/view/delete | Implemented | Document router |
| Session clear operation | Implemented | `/api/documents/session/clear` |
| Semantic search | Implemented with configured embeddings | `search` router and ML search pipeline |
| RAG chat | Implemented | Chat router and `ml_chat` pipeline |
| Streaming chat | Implemented | `/api/chat/stream` using SSE |
| Document analysis | Partially implemented | Real pipeline plus placeholder/fallback branches |
| Document comparison | Partially implemented | Groq/Gemini and heuristic fallbacks |
| Support chat | Implemented with Gemini dependency | `/api/support/chat` |
| API-key CRUD | Implemented as stored records | `/api/keys` routes; no middleware enforcement was found |
| User accounts/RBAC | Not implemented in active routes | No login/register route is included |
| Billing/subscriptions | Not implemented in active routes | No payment integration route is used |

## 6. Non-functional requirements

- The backend uses FastAPI async routes.
- CORS origins are environment-configurable.
- PDF extraction uses pypdf, PyMuPDF, OCR, then Gemini Vision fallbacks.
- Text is normalized and chunked with overlap.
- ChromaDB collections validate embedding dimensions.
- MongoDB operations are asynchronous through Motor.
- The frontend uses React 19, Vite, TypeScript, Zustand, and Axios.
- Accessibility and responsive behaviour exist in the UI but have not been formally audited.

## 7. User stories

- As a student, I can upload a PDF and view analysis.
- As a researcher, I can search exact concepts across my session documents.
- As a reader, I can ask a chat question and receive source citations.
- As a comparison user, I can select at least two documents.
- As a session owner, I can clear session documents and history.
- As a developer, I can use FastAPI-generated documentation.

## 8. Scope and limitations

Out of current active scope:

- Registered-user authentication and persistent accounts.
- Role-based authorization.
- Production billing.
- Collaborative workspaces.
- Citation export.
- Formal accessibility certification.
- Kubernetes or container deployment automation.

## 9. Dependencies and constraints

- MongoDB must be reachable for document metadata and chat history.
- An AI provider key is required for provider-backed analysis and chat.
- Sentence-transformers or a configured Gemini embedding backend is required for embeddings.
- Redis configuration is not a substitute for verified Redis availability.
- OCR requires Poppler and Tesseract system dependencies beyond the Python packages.

## 10. Success criteria

The product is successful in local/course evaluation when the backend health endpoint responds, frontend builds, routes behave with mocked infrastructure, documents process, and search/chat return either verified AI output or explicit fallback/error states.

Related specifications: [Architecture](ARCHITECTURE.md), [User Flow](USER_FLOW.md), [Acceptance Criteria](ACCEPTANCE_CRITERIA.md).
