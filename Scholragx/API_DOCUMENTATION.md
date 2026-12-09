# API Documentation — Scholragx

## 1. API overview

- Backend framework: FastAPI.
- Default local URL: `http://127.0.0.1:2022`.
- Frontend gateway URL: `http://127.0.0.1:3033`.
- OpenAPI UI: `/docs`.
- API version: no URL prefix version is implemented.
- Session header: `X-Session-ID`.
- No bearer/JWT authentication middleware was found in the active route set.

## 2. General errors

FastAPI generally returns HTTP 400/404/500 JSON objects with a `detail` field. SSE chat returns JSON `data:` error events rather than an HTTP JSON body for pipeline errors.

## 3. System

| Method | Path | Description |
|---|---|---|
| GET | `/` | Service welcome |
| GET | `/health` | Basic health |

## 4. Documents

The documents router is mounted at both `/documents` and `/api/documents`.

| Method | Path | Parameters/body | Response |
|---|---|---|---|
| GET | `/api/documents` | `page`, `limit`, `X-Session-ID` | `{documents,total,completedCount,page,limit,totalPages}` |
| POST | `/api/documents/session/clear` | `X-Session-ID` | Cleared document count |
| POST | `/api/documents/compare` | `{documentIds:string[]}` | Comparison object |
| GET | `/api/documents/{documentId}/view` | Session header | View metadata |
| GET | `/api/documents/{documentId}/download` | `inline=true/false` | PDF/text response |
| DELETE | `/api/documents/{documentId}` | Session header | Success message |
| GET | `/api/documents/{documentId}` | — | MongoDB document |
| GET | `/api/documents/{documentId}/analytics` | — | Document analysis |
| POST | `/api/documents/upload` | multipart `file`, optional `title`,`author`,`collection` | Uploaded document |
| POST | `/api/documents/upload-url` | `{url,title?,collection?}` | Uploaded document |
| POST | `/api/documents/upload-text` | `{text,title?,collection?}` | Uploaded document |
| POST | `/api/documents/{documentId}/analyze` | — | Stored analysis |

PDF size and MIME allowlist constraints are not implemented as explicit route-level validation. Upload status should be considered partial if processing fallback occurs.

## 5. Chat

| Method | Path | Body/parameters | Response |
|---|---|---|---|
| GET | `/api/chat/history/{documentId}` | `X-Session-ID` | `{document_id,chats,total}` |
| POST | `/api/chat` | `{query,documentIds?,document_ids?,collection?}` | `{message:{content,citations},suggestedQuestions}` |
| POST | `/api/chat/query` | `{query,document_id?,document_ids?}` | `{answer,sources}` |
| POST | `/api/chat/stream` | `{query,documentIds?,document_ids?,collection?}` | `text/event-stream` |
| DELETE | `/api/chat/history/{id}` | `X-Session-ID` | Deleted count |

The active pipeline reads `query`, not `message`, for chat payloads. The frontend should use the route-specific contract.

## 6. Analysis

| Method | Path | Body | Response |
|---|---|---|---|
| POST | `/api/analysis` | `{documentId,fullText,title?}` | Analysis object |
| GET | `/api/analysis/document/{documentId}` | — | Stored or placeholder analysis |
| GET | `/api/analysis/{documentId}` | Alias | Stored or placeholder analysis |
| POST | `/api/analysis/start` | `{documentId}` | `{jobId}` |
| POST | `/api/analysis/compare` | `{documentIds}` | Comparison object |

`/start` does not start a verified background job; it creates placeholder or existing analysis.

## 7. Search

| Method | Path | Body | Response |
|---|---|---|---|
| POST | `/api/search` | `{query,page?,limit?,document_ids?,documentIds?,collection?}` | Array of search results |

Search result fields: `documentId`, `title`, `snippet`, `fullText`, `relevanceScore`, `authors`, `year`, `section`, `chunkIndex`.

## 8. API-key records

| Method | Path | Body | Result |
|---|---|---|---|
| GET | `/api/keys/keys` | — | Key summaries |
| POST | `/api/keys/keys` | `{name}` | Returns key once |
| DELETE | `/api/keys/keys/{prefix}` | — | Revoked message |

These routes are CRUD operations for stored records; no active authentication enforcement is documented.

## 9. Support

| Method | Path | Body | Result |
|---|---|---|---|
| POST | `/api/support/chat` | `{message}` | `{reply,type}` |

## 10. Not implemented

No active routes were verified for user registration/login, JWT issuance, role management, billing, Razorpay, Stripe, webhooks, or rate-limit middleware.

Related: [Architecture](ARCHITECTURE.md), [Database Schema](DATABASE_SCHEMA.md), [Acceptance Criteria](ACCEPTANCE_CRITERIA.md).
