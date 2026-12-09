# User Flows — Scholragx

## 1. Roles and permissions

| Role | Current implementation |
|---|---|
| Guest/public session | Default behavior; session ID falls back to `public` |
| Session user | Documents and chats scoped by `X-Session-ID` |
| Registered user | Not implemented in active FastAPI routes |
| Administrator | No active RBAC route set |

## 2. Landing flow

```mermaid
%%{init: {'theme':'base','themeVariables': {'primaryColor':'#C0C0C0','primaryTextColor':'#111827','primaryBorderColor':'#D4AF37','lineColor':'#D4AF37'}}}%%
flowchart TD
    A[Open /] --> B{Choose action}
    B --> C[Dashboard]
    B --> D[System]
    B --> E[Documentation]
    C --> F[Application routes]
```

## 3. Upload PDF

```mermaid
%%{init: {'theme':'base','themeVariables': {'primaryColor':'#C0C0C0','primaryTextColor':'#111827','primaryBorderColor':'#D4AF37','lineColor':'#D4AF37'}}}%%
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant A as FastAPI
    participant DB as MongoDB
    participant V as ChromaDB

    U->>F: Select PDF and optional metadata
    F->>A: POST multipart /api/documents/upload
    A->>A: Extract text
    A->>A: Chunk and embed text
    A->>V: Store chunks
    A->>A: Generate analysis or fallback
    A->>DB: Insert document metadata
    A-->>F: Document response
    F-->>U: Show document
```

## 4. Upload URL or text

- URL: submit `url`, optional title and collection.
- Text: submit `text`, optional title and collection.
- FastAPI extracts/processes text and stores MongoDB metadata.
- URL extraction failure returns partial document metadata with a fallback summary.
- Text processing failure returns a limited-analysis document instead of rejecting the upload.

## 5. Search flow

1. Choose an optional collection or document IDs.
2. Enter a non-empty query.
3. Backend restricts results to the current session.
4. Backend requests semantic search.
5. Results are enriched and paginated.
6. Empty query returns an empty array.

## 6. Chat flow

1. Open chat and choose context.
2. Send a query.
3. Backend verifies document IDs against the session.
4. Backend retrieves document chunks.
5. Provider response is returned or SSE-streamed.
6. History can be retrieved or deleted.

## 7. Document comparison

1. Select at least two documents.
2. Submit `documentIds`.
3. Backend builds stored analysis context.
4. Groq or Gemini may generate structured comparison.
5. A heuristic or placeholder fallback can be returned.
6. `aiGenerated` indicates whether AI JSON was accepted.

## 8. Session clear

1. Send `/api/documents/session/clear`.
2. The route refuses to clear the `public` session.
3. Named session documents are located.
4. PDF files and vector chunks are removed.
5. MongoDB documents and chat records are deleted.

## 9. Error paths

- Missing URL/text/document ID: HTTP 400.
- Missing document: HTTP 404.
- AI/processing failure: route-specific fallback or HTTP 500.
- Search failure: HTTP 500 with semantic-search detail.
- Public session clear: explicit success message without deletion.
- Provider unavailable: provider-specific code may return fallback content.

## 10. Logout

No logout workflow is implemented because no login/session authentication system is active. Browser preferences and chat state may persist in Zustand/local storage.

Related: [PRD](PRD.md), [Design](DESIGN.md), [API Documentation](API_DOCUMENTATION.md), [Acceptance Criteria](ACCEPTANCE_CRITERIA.md).
