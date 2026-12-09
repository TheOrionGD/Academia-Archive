# Acceptance Criteria — Scholragx

## 1. AC-01: Backend starts

**Preconditions:** Python dependencies installed and configuration available.

- `uvicorn app.main:app --host 0.0.0.0 --port 2022` starts without import failure.
- `GET /` returns the welcome response.
- `GET /health` returns `{ "status": "healthy", "service": "Scholragx API" }`.
- MongoDB and Redis failures are logged without making route import fail.

**Status:** Unverified.

## 2. AC-02: Frontend starts and builds

**Preconditions:** Node dependencies installed.

- `npm run dev` serves at port 3033.
- `/api` is proxied to port 2022.
- `npm run lint` completes type checking.
- `npm run build` creates a production bundle.

**Status:** Unverified.

## 3. AC-03: PDF upload

**Preconditions:** FastAPI running and session header supplied.

- POST multipart `/api/documents/upload` with a PDF returns a document response.
- The document receives `documentId`, `sessionId`, `title`, `status`, and `analysis`.
- Text is extracted by pypdf, PyMuPDF, OCR, or Gemini Vision fallback.
- Text is chunked and embeddings are stored when an embedding backend is available.

**Status:** Partially verified by source; end-to-end unverified.

## 4. AC-04: URL and text upload

- POST `/api/documents/upload-url` requires `url`.
- Missing URL returns HTTP 400.
- POST `/api/documents/upload-text` requires `text`.
- Missing text returns HTTP 400.
- Successful sources store document metadata for the current session.

**Status:** Partially implemented and unverified.

## 5. AC-05: Document listing

- GET `/api/documents?page=1&limit=10` returns pagination fields.
- Results are restricted to the header/query session.
- `completedCount` reflects completed status in that session.

**Status:** Implemented; unverified.

## 6. AC-06: Document deletion

- DELETE `/api/documents/{documentId}` removes matching session document.
- A document in another session returns HTTP 404.
- PDF file and Chroma chunks are removed on success or logged on failure.

**Status:** Implemented; unverified.

## 7. AC-07: Semantic search

- Empty query returns `[]`.
- Non-empty query searches only session documents.
- Optional document IDs are restricted to valid session IDs.
- Results contain the documented search-result fields.
- Provider failure returns HTTP 500.

**Status:** Implemented; unverified.

## 8. AC-08: Chat

- POST `/api/chat/query` requires a query.
- Document IDs are restricted to session documents.
- Provider success returns `answer` and `sources`.
- Provider failure returns a route-specific error object or HTTP/SSE error.
- POST `/api/chat/stream` returns `text/event-stream` data events.

**Status:** Implemented; unverified.

## 9. AC-09: Analysis

- POST `/api/analysis` requires `documentId` and `fullText`.
- Missing fields return HTTP 400.
- `/api/analysis/start` must not be interpreted as a real background job.
- Placeholder analysis is visibly identified as fallback behavior.

**Status:** Partial.

## 10. AC-10: Comparison

- `documentIds` must be an array.
- Fewer than two documents returns a no-comparison response.
- AI output is marked `aiGenerated=true` only when parsed successfully.
- Heuristic or placeholder output is marked false.

**Status:** Partial.

## 11. AC-11: Session isolation

- Session ID is read from `X-Session-ID`.
- Missing header falls back to `public`.
- Public session is not cleared.
- Named session clear deletes that session’s documents and chat history.

**Status:** Implemented; unverified.

## 12. AC-12: Tests

- Backend pytest suite can execute with mocked infrastructure.
- Tests do not require real MongoDB or AI providers.
- Frontend lint/build can execute without external services.

**Status:** Unverified.

## 13. Negative and edge cases

| Scenario | Expected |
|---|---|
| Missing upload file | HTTP 422/400 |
| Missing URL/text | HTTP 400 |
| Unknown document ID | HTTP 404 |
| Cross-session document access | HTTP 404 |
| Empty search query | `[]` |
| Invalid `documentIds` type | HTTP 400 |
| Provider unavailable | Explicit fallback/error, no success-shaped invented answer |
| Public session clear | No data deletion |

Related: [TASK.md](TASK.md), [API Documentation](API_DOCUMENTATION.md), [Security.md](SECURITY.md).
