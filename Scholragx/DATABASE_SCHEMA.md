# Database Schema — Scholragx

## 1. Database technologies

| Store | Driver/technology | Role | Status |
|---|---|---|---|
| MongoDB | Motor AsyncIOMotorClient | Application metadata, documents, chat, API-key records | Implemented; connection unverified |
| ChromaDB | PersistentClient | Per-document embeddings and chunk text | Implemented |
| SQLite | better-sqlite3 | Frontend gateway startup cache/schema | Implemented |

## 2. MongoDB configuration

The database name and URI come from `MONGODB_URI` and `DATABASE_NAME`. Default URI is `mongodb://localhost:27017` and default database name is `scholragx_db`.

No formal Pydantic/Mongo schema migration is used for the MongoDB collections. Data shapes are verified only by router operations.

## 3. MongoDB `documents`

Observed fields:

| Field | Type | Required in code | Description |
|---|---|---|---|
| `documentId` | string | Yes | UUID or `doc_<hex>` identifier |
| `id` | string | Optional compatibility | Same logical ID as `documentId` |
| `_id` | ObjectId | Mongo-generated | Mongo identifier |
| `sessionId` | string | Set on upload | Session isolation key |
| `title` | string | Yes | Display title |
| `filename` | string | Optional | Original PDF filename |
| `content` | string | Optional | Extracted or pasted text |
| `status` | string | Set to completed | Processing status |
| `analysis` | object | Optional | Generated or fallback analysis |
| `keywords` | array of strings | Optional | Derived key insights |
| `uploadDate` | ISO string | Set on upload | Upload timestamp |
| `year` | integer | Optional | PDF year or current year |
| `authors` | array of strings | Optional | Supplied author |
| `fileUrl` | string | PDF upload | Download URL |
| `sourceUrl` | string | URL upload | Original URL |
| `userId` | string | Set to public | Legacy/public owner field |
| `collection` | string/null | Optional | Collection label |
| `metadata` | object | Legacy/optional | Additional document metadata |

## 4. MongoDB `chat_history`

Observed fields:

| Field | Type | Description |
|---|---|---|
| `document_id` | string | Document association |
| `sessionId` | string | Session association |
| `query` | string | User query |
| `answer` | string | Generated response |
| `timestamp` | string/datetime | History timestamp |

The active chat pipeline is also configured to clean legacy `chats` records.

## 5. MongoDB `chats`

Legacy compatibility collection. Legacy code used fields including `document_id`, `sessionId`, `query`, `answer`, and timestamps. It is not the primary documented chat-history collection.

## 6. MongoDB `api_keys`

| Field | Type | Description |
|---|---|---|
| `name` | string | Human-readable name |
| `prefix` | string | Public lookup prefix |
| `key` | string | Generated key |
| `createdAt` | datetime | Creation timestamp |
| `lastUsedAt` | datetime/null | Last-use timestamp |

API-key CRUD is implemented, but source inspection found no API-key authentication middleware consuming these records.

## 7. MongoDB `gemini_api_keys`

Used by the key-pool service. Observed fields include `key`, `isActive`, `usageCount`, `limit`, `lastReset`, and `lastUsed`.

Operational use is partial and provider behavior is unverified.

## 8. ChromaDB collections

One collection is created per document:

- Local embedding suffix: `_v3_local`
- Gemini remote suffix: `_v<dimension>_remote`
- Collection name base: `doc_<documentId with hyphens replaced by underscores>`

Chunk metadata:

| Field | Type |
|---|---|
| `document_id` | string |
| `chunk_index` | integer |
| `chunk_text` | string prefix |
| `section` | string |
| `pageNumber` | integer/null |
| `charStart` | integer |

## 9. SQLite gateway tables

The Express gateway creates:

| Table | Key fields |
|---|---|
| `documents` | `id`, `title`, `authors`, `year`, `uploadDate`, `abstract`, `keywords`, `status`, `fileUrl`, `userId` |
| `users` | `id`, `email`, `displayName`, `photoURL`, `role`, `createdAt` |
| `metrics` | `id`, `totalDocuments`, `apiRequestsLast24h`, `activeUsersToday` |

These tables are initialized but are not the primary route data store.

## 10. Lifecycle

- Upload inserts or updates MongoDB document metadata.
- Processing stores Chroma chunks.
- Deletion removes MongoDB metadata, local PDF, and Chroma collection.
- Session clear removes session documents and chat collections/history.
- Cleanup service deletes stale named-session documents older than two hours; public-session documents are excluded.

## 11. Integrity considerations

- MongoDB has no schema-enforced constraints in source.
- Session filtering is application-level.
- Chroma dimensions are validated manually.
- Deletion of Chroma data is best-effort and may log failure.
- Public sessions are intentionally not cleared by `/session/clear`.

Related: [Architecture](ARCHITECTURE.md), [API Documentation](API_DOCUMENTATION.md), [Security](SECURITY.md).
