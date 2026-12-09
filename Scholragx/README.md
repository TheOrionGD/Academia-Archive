<table align="center" width="100%">
  <tr>
    <td align="center" style="border: 2px solid #C9A227; padding: 28px; background-color: #414A4C;">
      <h1 align="center"><strong>Scholragx</strong></h1>
      <p align="center">
        <em>An AI-powered academic research assistant for document ingestion, semantic retrieval, analysis, and chat.</em>
      </p>
    </td>
  </tr>
</table>

---

<p align="center">
  <img src="frontend/public/logo.png" alt="Scholragx â€” Project Banner" width="100%" />
</p>

---
  [![License](https://img.shields.io/badge/License-MIT-C9A227?style=flat-square)](LICENSE)
  [![Status](https://img.shields.io/badge/Status-Course%20Project-C0C0C0?style=flat-square)]()
  [![Technology](https://img.shields.io/badge/Built%20With-FastAPI%20%7C%20React-D4AF77?style=flat-square)]()

---

<p align="center">
  <strong>Process academic PDFs, URLs, and text; retrieve relevant document context; and interact with research material through RAG chat.</strong>
</p>

---

## 1. Project Title and Tagline

### Scholragx

Scholragx is a full-stack academic research application implemented as a React and TypeScript frontend plus a FastAPI backend. It processes PDF, URL, and pasted-text sources, extracts and chunks text, stores document metadata and embeddings, generates document analysis, searches session documents semantically, and provides Groq/Gemini-backed chat and document comparison workflows.

The repository is a semester course-end project. It demonstrates document ingestion, retrieval-augmented generation, persistent storage, session-scoped document handling, and a responsive research workspace. Its active API is open-access rather than authenticated, and session isolation is based on `X-Session-ID`.

**Tagline:** Turn academic documents into searchable, discussable research context.

| Project information | Details |
|---|---|
| Project name | Scholragx |
| Project category | Full-stack AI academic research web application |
| Primary domain | Academic research, document analysis, and semantic retrieval |
| Development status | Implemented with partial and unverified integrations |
| Primary language | Python and TypeScript |
| Main framework | FastAPI and React/Vite |
| Repository | https://github.com/TheOrionGD/Scholragx |
| License | MIT |

### Project identity

Scholragx distinguishes itself by combining document ingestion, text extraction, chunking, vector retrieval, LLM analysis, document comparison, and chat in a single research interface. It also maintains session-scoped document and chat data without requiring the active API routes to implement account login.

The primary objective is to reduce the manual effort involved in reading, indexing, searching, summarizing, and discussing academic documents. The repository represents a web application with an Express/TypeScript development gateway, a Python FastAPI service, MongoDB metadata storage, and persistent ChromaDB vector storage.

### Project objectives

1. Accept PDF uploads, webpage URLs, and pasted text.
2. Extract and normalize academic document text using local and provider fallbacks.
3. Store document metadata, text, analysis, and embedding chunks.
4. Provide session-scoped semantic search, RAG chat, and document comparison.

---

## 2. Visual Showcase

### Primary application preview

![Primary application preview](frontend/src/assets/Screenshot%202026-05-08%20091438.png)

*Figure 1: An existing application interface screenshot from the repository.*

### Additional visual references

| Preview | Description |
|---|---|
| ![Screenshot 1](frontend/src/assets/Screenshot%202026-05-08%20091438.png) | Interface view captured during repository development |
| ![Screenshot 2](frontend/src/assets/Screenshot%202026-05-08%20091327.png) | Interface view captured during repository development |
| ![Screenshot 3](frontend/src/assets/Screenshot%202026-05-08%20091139.png) | Interface view captured during repository development |

### Architecture preview

```mermaid
%%{init: {'theme':'base','themeVariables': {'primaryColor':'#C0C0C0','primaryTextColor':'#414A4C','primaryBorderColor':'#C9A227','lineColor':'#C9A227','secondaryColor':'#E5E7EB','tertiaryColor':'#F8FAFC'}}}%%
flowchart LR
    Browser[React/Vite Browser] --> Gateway[Express Gateway]
    Gateway -->|/api proxy| FastAPI[FastAPI Backend]
    FastAPI --> Mongo[(MongoDB)]
    FastAPI --> Chroma[(ChromaDB)]
    FastAPI --> Redis[(Redis configured)]
    FastAPI --> Providers[Groq / Gemini]
```

*Figure 2: Verified source-level architecture of the frontend, gateway, backend, storage, and provider integrations.*

### Visual asset information

- Main interface: React route shell with a landing page and application dashboard
- Navigation: Sidebar or mobile drawer with dashboard, documents, collections, search, chat, compare, analytics, tags, and settings
- Primary workflow: Upload or add source, extract text, analyze and index, search or chat
- Responsive behavior: Desktop sidebar and mobile drawer patterns are implemented; formal multi-device verification is unavailable
- Design characteristics: Futuristic glass-style UI, cyan/blue runtime accents, silver/gold documentation identity, dark mode persisted by Zustand

Additional repository screenshots and presentation assets are available in `frontend/src/assets/`, `Docs/`, and `frontend/public/`.

> The displayed screenshots are actual repository assets. The source contains no dedicated `assets/documentation` directory.

---

## 3. About the Project

### Project overview

Scholragx is a semester course-end project created to provide a practical interface for academic document processing. Its frontend is implemented with React 19 and TypeScript, while the backend uses Python and FastAPI. The system combines document parsing, embeddings, MongoDB metadata, ChromaDB retrieval, and multiple AI-provider code paths.

The repository is designed for local development or course demonstration. MongoDB, Redis, Groq, Gemini, Hugging Face, OCR binaries, and embedding backends are external or environment-dependent components. Their presence in configuration or source does not prove that every integration is operational in the current environment.

### Problem statement

Researchers, students, and educators often need to locate concepts, summarize methodology, and discuss findings across dense academic documents. Manual reading and isolated PDF search can make relevant context difficult to find and compare.

The repository addresses this by converting supported sources into text, splitting that text into chunks, producing embeddings, storing metadata, and exposing search and chat interfaces.

### Proposed solution

Scholragx implements the following core workflow:

1. Accept a PDF, webpage URL, or pasted text.
2. Extract text using pypdf, PyMuPDF, OCR, or a Gemini Vision fallback.
3. Normalize and chunk text with overlap.
4. Generate embeddings with a local Sentence Transformers model or a configured Gemini embedding backend.
5. Store per-document vector collections in ChromaDB.
6. Save document metadata and analysis in MongoDB.
7. Search and chat over session-owned documents.

### Target audience

| Audience | Requirement | Relevant functionality |
|---|---|---|
| Student researcher | Quickly review papers and ask focused questions | PDF upload, analysis, search, RAG chat |
| Academic researcher | Compare methodology and findings | Document comparison and analytics |
| Educator | Inspect and discuss source material | Text/URL ingestion, document library, chat |
| Course evaluator | Verify implementation and architecture | FastAPI routes, tests, diagrams, documentation |

### Project scope

**Included in the current implementation**

- PDF, URL, and pasted-text document routes.
- pypdf/PyMuPDF/OCR/Gemini text extraction fallbacks.
- Per-document ChromaDB collections and local or remote embedding support.
- MongoDB document metadata and chat-history routes.
- Semantic search, RAG chat, SSE streaming, support chat, and comparisons.
- React routes for dashboard, documents, collections, search, chat, compare, analytics, tags, and settings.

**Partially implemented**

- Real AI analysis and comparison with provider or heuristic fallbacks.
- Redis/ARQ configuration.
- OCR and provider-dependent processing.
- API-key storage and management.

**Outside the current implementation**

- Verified account registration/login and role-based authorization.
- Billing and payment processing.
- Collaborative workspaces.
- Verified production Kubernetes or container deployment.
- Formal accessibility certification and visual-regression testing.

### Current implementation status

The frontend routes and gateway, FastAPI routers, data access, PDF/text processing, vector storage, and RAG pipelines are present in source. MongoDB, Redis, provider credentials, OCR binaries, and external runtime services are not operationally verified by source inspection alone. Several analysis and comparison paths include fallback or placeholder behavior that is separate from provider-generated output.

---

## 4. Why This Project Matters

### Practical problem

Academic material is commonly dense, long, and distributed across many PDF and web sources. Basic keyword search may miss semantic relationships, while manual summarization does not scale across large document sets.

### Existing challenges

1. **Text extraction:** Scanned PDFs or complex layouts may require OCR or vision fallbacks.
2. **Context retrieval:** Relevant passages must be identified without sending an entire document to an LLM.
3. **Session isolation:** Document and chat data must remain separated between browser sessions.
4. **Provider reliability:** Groq, Gemini, Hugging Face, and external embeddings may be unavailable or misconfigured.
5. **Partial processing:** A service failure should not silently produce fabricated results.

### Project approach

Scholragx uses a staged extraction pipeline, normalized text chunks, embeddings, and per-document ChromaDB collections. It retrieves only relevant chunks and adds those chunks to a chat prompt. Source metadata and page/section information are returned with the generated response where available.

### Expected benefits

| Area | Expected benefit | Implementation evidence |
|---|---|---|
| Document review | Faster access to summaries and passages | Analysis pipeline and document analytics route |
| Semantic search | Retrieval by meaning rather than exact keywords | ChromaDB search and session document filtering |
| Chat | Document-grounded question answering | RAG chat pipeline and source citations |
| Comparison | Side-by-side methodology and finding context | `/api/documents/compare` and analysis comparison route |
| Session workflows | Short-lived separation of document state | `X-Session-ID` and MongoDB session fields |

### Limitations and practical considerations

AI output depends on external provider availability and valid API credentials. Search quality depends on extraction quality, chunking, embedding model compatibility, and document dimensions. MongoDB and Redis connections are configuration-dependent. The public session fallback is not authenticated security.

---

## 5. Key Features

### Feature 01 â€” PDF document ingestion

**Purpose:** Convert uploaded academic PDFs into searchable document text.

**Description:** The document route writes PDF bytes to local storage, then calls the processing pipeline to extract text.

**How it works:**

1. The frontend sends multipart PDF data.
2. FastAPI saves the file and generates a UUID document ID.
3. The pipeline tries pypdf, PyMuPDF, OCR, and Gemini Vision.
4. Text is cleaned, chunked, embedded, and saved.

**Technical implementation:** FastAPI, pypdf, PyMuPDF, pdf2image, pytesseract, LangChain text splitters, ChromaDB.

**User benefit:** Documents can become searchable and available for analysis and chat.

**Implementation status:** IMPLEMENTED_NOT_FULLY_VERIFIED

### Feature 02 â€” URL and pasted-text ingestion

**Purpose:** Add research sources that do not originate as uploaded PDFs.

**Description:** URL ingestion downloads webpage content and removes script/style elements before text processing. Pasted text is accepted directly.

**How it works:**

1. The client posts a URL or text payload.
2. The backend validates the required field.
3. Text is processed into chunks and embeddings.
4. Document metadata and analysis are inserted into MongoDB.

**Technical implementation:** HTTPX, BeautifulSoup4, FastAPI, text-processing pipelines.

**User benefit:** Supports both webpage and direct text research sources.

**Implementation status:** IMPLEMENTED_NOT_FULLY_VERIFIED

### Feature 03 â€” Semantic search

**Purpose:** Locate document passages related to a natural-language query.

**Description:** Search is restricted to documents associated with the current session and optional collection or document filter.

**How it works:**

1. The backend validates and normalizes the query.
2. Session documents are loaded from MongoDB.
3. Query embeddings are used to retrieve chunks.
4. Results are enriched with metadata, sorted, and paginated.

**Technical implementation:** Sentence Transformers or Gemini embeddings, ChromaDB, Motor, FastAPI.

**User benefit:** Users can find relevant passages without exact keyword matching.

**Implementation status:** IMPLEMENTED_NOT_FULLY_VERIFIED

### Feature 04 â€” RAG chat

**Purpose:** Answer questions using relevant document context.

**Description:** The chat pipeline retrieves context chunks, builds a source-cited prompt, and calls Groq or Gemini.

**How it works:**

1. Session and document filters are validated.
2. Relevant chunks are retrieved and limited to a context budget.
3. A prompt includes `[Source N]` citation instructions.
4. Groq or Gemini generates an answer; SSE mode streams Groq output.

**Technical implementation:** `ml_chat.py`, `ml_search.py`, Groq, Gemini.

**User benefit:** Responses can be grounded in retrieved document passages.

**Implementation status:** IMPLEMENTED_NOT_FULLY_VERIFIED

### Feature 05 â€” Document analysis

**Purpose:** Generate summaries and academic insights.

**Description:** Analysis uses provider-backed content where available and retains placeholder/fallback behavior for missing provider or processing results.

**How it works:**

1. Document text or a document ID is received.
2. The analysis pipeline produces a structured result.
3. The result is stored in document metadata when available.
4. The API returns stored or fallback analysis.

**Technical implementation:** Gemini, Groq, FastAPI, MongoDB.

**User benefit:** Users can inspect summaries, methodology, results, limitations, and insights.

**Implementation status:** PARTIALLY_IMPLEMENTED

### Feature 06 â€” Document comparison

**Purpose:** Compare methodology, findings, themes, and gaps across documents.

**Description:** The backend retrieves at least two documents and may generate structured comparison JSON through Groq or Gemini.

**How it works:**

1. Document IDs are submitted.
2. Stored analysis context is assembled.
3. A provider generates structured comparison JSON.
4. Parsed AI output is marked `aiGenerated=true`; fallback comparison is marked false.

**Technical implementation:** Groq/Gemini provider clients and MongoDB document analysis.

**User benefit:** Supports higher-level cross-paper understanding.

**Implementation status:** PARTIALLY_IMPLEMENTED

### Feature inventory

| Feature | Module | Status | Verification evidence |
|---|---|---|---|
| PDF upload | `backend/app/routers/documents.py` | Implemented; unverified end-to-end | Source route and processing pipeline |
| URL upload | `document_ingestion_service.py` | Implemented; unverified | HTTPX/BeautifulSoup implementation |
| Text upload | `documents.py` | Implemented; unverified | FastAPI route |
| Document library | MongoDB `documents` collection | Implemented; unverified | List/delete/view routes |
| Session clear | `/api/documents/session/clear` | Implemented; unverified | Route removes session documents, files, vectors, and chat records |
| Semantic search | `search.py`, `ml_search.py` | Implemented; unverified | Source pipeline |
| RAG chat | `chat.py`, `ml_chat.py` | Implemented; unverified | Source pipeline and SSE route |
| Analysis | `analysis.py`, `ml_analyze.py` | Partial | Provider and placeholder branches |
| Comparison | `analysis.py`, `documents.py` | Partial | Provider and heuristic branches |
| Support chat | `/api/support/chat` | Implemented; unverified | Gemini `generate_content` call |
| API-key records | `/api/keys` | Implemented CRUD; middleware absent | MongoDB CRUD routes |

### Supporting capabilities

- Dark/light mode and compact-mode UI preferences persisted in local Zustand storage.
- Sidebar/mobile drawer navigation.
- Lazy-loaded React routes and route-level fallback loader.
- Express gateway with `/api` proxy and SQLite startup cache.
- FastAPI OpenAPI documentation at `/docs`.
- Local PDF download/view handling and fallback placeholder PDF behavior.

---

## 6. How It Works

### System execution overview

The backend loads Pydantic settings, connects to MongoDB and Redis during FastAPI lifespan startup, initializes ChromaDB status information, creates a cleanup task, and registers document/chat/analysis/search/key/support routers. The frontend is served through Vite in development or Express static assets in production mode. The gateway proxies `/api` traffic to FastAPI.

### Primary execution lifecycle

```mermaid
flowchart TD
    A[Application Initialization] --> B[Environment Settings]
    B --> C[MongoDB and Redis Startup]
    C --> D[FastAPI Routers and CORS]
    D --> E[Source Upload or Query]
    E --> F[Session and Input Validation]
    F --> G[Text Extraction or Retrieval]
    G --> H[ChromaDB and MongoDB Processing]
    H --> I[Groq or Gemini Processing]
    I --> J[JSON or SSE Response]
    J --> K[React Interface Presentation]
```

*The diagram represents the actual repository execution flow; external services remain environment-dependent.*

### Request processing

1. **Input:** Multipart PDF, JSON URL/text, search query, chat payload, or document ID.
2. **Validation:** FastAPI required fields, route-specific dict checks, and session/document filtering.
3. **Processing:** Text extraction, normalization, chunking, embedding, retrieval, or provider generation.
4. **Persistence:** MongoDB metadata/chat/API-key records and ChromaDB chunk embeddings.
5. **Response:** JSON documents/results or text/event-stream chat events.
6. **Error handling:** HTTP 400/404/500 responses, provider fallback, route-specific fallback content, or SSE error events.

### Component interaction

React communicates through Axios and the Express gateway. Express proxies `/api` to `127.0.0.1:2022`. FastAPI stores metadata in MongoDB and vectors in ChromaDB, while provider clients communicate with Groq or Gemini. Redis configuration is loaded, but no verified Redis queue worker workflow is connected to the primary route lifecycle.

### Data lifecycle

Data enters as PDF bytes, webpage text, pasted text, or chat/query payloads. PDF text is cleaned and chunked; embeddings are persisted in per-document collections; document metadata is inserted or retrieved in MongoDB. Search and chat read MongoDB and ChromaDB; deletion removes MongoDB metadata, local PDF storage, and the Chroma collection. Session clear removes associated document/chat records.

### Failure handling

Missing required fields return HTTP 400. Unknown documents return HTTP 404. Processing exceptions may use route fallback content rather than failing, particularly for URL/text uploads and AI analysis. Search exceptions return HTTP 500. Chat providers fall back between Groq and Gemini where configured. The code does not guarantee that every fallback is factually complete or provider-verified.

---

## 7. Technology Stack

### Technology overview

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Language | Python | Environment-dependent | Backend processing and AI pipelines |
| Language | TypeScript | 5.8.x manifest | Frontend and Express gateway |
| Frontend | React | 19.2.4 manifest | UI components |
| Frontend | Vite | 8.0.8 manifest | Development server and build |
| Backend | FastAPI | Manifest package | HTTP/SSE API |
| Backend | Uvicorn | Requirements package | ASGI server |
| Database | MongoDB/Motor | Motor manifest | Primary metadata and history |
| Vector storage | ChromaDB | Requirements package | Document chunks and embeddings |
| Local gateway database | better-sqlite3 | 12.9.0 manifest | Gateway startup tables/cache |
| Authentication | None active | â€” | Session-ID scoping only |
| API | REST and SSE | FastAPI | Frontend/backend communication |
| Testing | pytest/pytest-asyncio | Requirements/test configuration | Backend test suite |
| Deployment | No verified automation | â€” | Local scripts and Express/Vite/Uvicorn processes |

### Programming languages

- Python implements the FastAPI backend, document pipelines, providers, MongoDB access, and vector retrieval.
- TypeScript/JavaScript implements React pages, Zustand state, Express gateway proxying, and Vite configuration.
- CSS/Tailwind implements the interface theme and responsive layout.
- YAML/Markdown support OpenAPI and repository documentation.

### Frontend technologies

React Router defines public and application routes. Zustand persists theme, language, compact mode, sidebar state, sessions, and collection selection. Axios communicates with the API. Tailwind CSS 4 provides styling, Framer Motion provides animation, Sonner provides notifications, and React Query is declared as a dependency.

### Backend technologies

FastAPI provides routes and SSE. Pydantic and Pydantic Settings validate payload/configuration. Motor performs async MongoDB operations. pypdf/PyMuPDF, LangChain text splitters, HTTPX, and BeautifulSoup implement document processing. ChromaDB performs vector persistence and retrieval.

### Database and storage

MongoDB stores documents, chat history, API-key records, and related metadata. ChromaDB stores per-document embeddings and chunks. The Express gateway initializes SQLite tables for `documents`, `users`, and `metrics`, but route data is primarily MongoDB-backed.

### External integrations

| Integration | Purpose | Connection method | Status |
|---|---|---|---|
| MongoDB | Document and chat metadata | `MONGODB_URI` | Implemented; operational status unverified |
| Redis | Startup/cache/queue configuration | `REDIS_URI` | Configured; worker use unverified |
| Groq | RAG chat/comparison | `GROQ_API_KEY` | Implemented; key-dependent |
| Gemini | Analysis, embeddings, vision fallback | Gemini keys/models | Implemented; key-dependent |
| Hugging Face | Local/provider support/token use | `HF_TOKEN` | Configured; operational status unverified |
| HTTP websites | URL source ingestion | HTTPX/BeautifulSoup | Implemented; external availability dependent |

### Development and build tools

- npm is used for frontend dependencies and scripts.
- Vite builds the frontend.
- TypeScript compiler is run through `npm run lint`.
- Python pip/requirements manage backend dependencies.
- pytest and pytest-asyncio support backend tests.
- No Docker, Compose, Kubernetes, or CI workflow was verified as operational.

---

## 8. Application Preview

### Interface overview

The interface includes a public landing page, system page, documentation route, and application shell. The application routes include dashboard, document library, collections, semantic search, chat, comparison, analytics, tags, and settings.

### Landing and system views

![Interface preview](frontend/src/assets/Screenshot%202026-05-08%20090633.png)

**Purpose:** Present project/system information and entry to the application.

**Main elements:**
- Public navigation and landing content.
- System and documentation sections.
- Application route entry points.

**User interaction:** Route navigation changes the active React page without account authentication.

### Document and research workspace

![Interface preview](frontend/src/assets/Screenshot%202026-05-08%20090520.png)

**Purpose:** Display the document-oriented application workspace.

**Main elements:**
- Sidebar/mobile navigation.
- Document or collection views.
- Search, chat, analytics, comparison, and settings surfaces.

**User interaction:** Users switch routes, upload sources, select documents, and trigger API-backed workflows.

### Responsive behavior

The store supports a mobile drawer and sidebar toggling. Tailwind and the application shell provide responsive layout behavior. No device matrix or automated responsive-test evidence was identified.

### Non-visual project preview

The backend exposes:

- `GET /health`
- `GET /docs`
- `/api/documents`
- `/api/chat`
- `/api/analysis`
- `/api/search`
- `/api/keys`
- `/api/support`

API details are documented in [API_DOCUMENTATION.md](API_DOCUMENTATION.md).

---

## 9. Getting Started

### Prerequisites

Ensure the following are available where applicable:

| Requirement | Minimum version | Purpose |
|---|---|---|
| Python | No pinned repository version | FastAPI backend |
| Node.js | No pinned repository version | Frontend/Vite and Express gateway |
| npm | Bundled with Node | Frontend dependencies |
| MongoDB | Local or URI-compatible service | Document metadata |
| Redis | Optional for Redis configuration | Cache/queue integration |
| Poppler and Tesseract | System-dependent | OCR fallback |

The repository does not define a pinned Python or Node runtime in an authoritative `.nvmrc` or Python version file.

### Clone the repository

```bash
git clone https://github.com/TheOrionGD/Scholragx.git
cd Scholragx
```

### Install dependencies

```bash
cd backend
pip install -r requirements.txt

cd ../frontend
npm install
```

### Environment configuration

Create a backend environment file using the repository template:

```bash
cp .env.example backend/.env
```

Configure the required variables:

```env
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=scholragx_db
REDIS_URI=redis://127.0.0.1:6379
GROQ_API_KEY=
GEMINI_API_KEY=
HF_TOKEN=
VITE_API_URL=http://127.0.0.1:2022/api
```

| Variable | Required | Purpose |
|---|---|---|
| `MONGODB_URI` | For document persistence | MongoDB connection |
| `DATABASE_NAME` | Optional; defaults to `scholragx_db` | MongoDB database |
| `REDIS_URI` | Redis-enabled work | Redis connection |
| `GROQ_API_KEY` | Groq chat/provider | Groq API |
| `GEMINI_API_KEY` | Gemini analysis/vision/provider | Gemini API |
| `HF_TOKEN` | Hugging Face features | Optional provider/token access |
| `VITE_API_URL` | Optional frontend override | API base URL |

Never commit real credentials or secrets.

### Database setup

Configure MongoDB by setting `MONGODB_URI` and `DATABASE_NAME`. The FastAPI lifespan attempts to connect during startup. MongoDB collections are created through application operations; no migration command or formal schema migration was identified.

```bash
# No verified repository migration command is required for the active MongoDB routes.
```

The Express gateway additionally initializes SQLite tables in `frontend/research.db` at startup.

### Start the development environment

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 2022
```

In a second terminal:

```bash
cd frontend
npm run dev
```

The local URLs are `http://localhost:3033` for the frontend and `http://127.0.0.1:2022` for the backend.

### Build the application

```bash
cd frontend
npm run build
```

No verified backend build or container build command is provided.

### Run tests

```bash
cd backend
pytest
```

The suite uses mocked infrastructure and is identified by `backend/pytest.ini`.

### Verify installation

When the backend is available, verify `GET http://127.0.0.1:2022/health`. FastAPI documentation should be available at `/docs`.

### Troubleshooting

| Problem | Possible cause | Resolution |
|---|---|---|
| Backend cannot connect to MongoDB | Invalid URI or unavailable service | Verify `MONGODB_URI` and service availability |
| Provider response failure | Missing or invalid API key | Configure the relevant provider environment variable |
| Chroma dimension mismatch | Embedding backend changed after storage | Remove generated Chroma data only if safe, then restart |
| Frontend cannot reach API | Wrong API origin or backend not running | Verify port 2022 and `VITE_API_URL` |
| OCR extraction fails | Missing Poppler/Tesseract binaries | Install system OCR dependencies |
| PDF text is empty | Scanned/layout-dependent PDF | Use OCR or Gemini Vision fallback where configured |

---

## 10. How to Use

### Initial access

Open `http://localhost:3033`, use the landing or system pages, or navigate directly to the application routes. The active API uses public/session-based document ownership rather than login.

### Authentication workflow

No verified registration, login, logout, password recovery, or JWT authorization workflow is implemented in the active FastAPI router set. A client may supply `X-Session-ID`; otherwise the session defaults to `public`.

### Main application workflow

1. Choose PDF, URL, or pasted text source.
2. FastAPI extracts and processes the source.
3. Document metadata and analysis are stored.
4. ChromaDB stores searchable text chunks.
5. Search or chat selects session-owned documents.
6. The interface presents results, answer, and source metadata.

### PDF documents

**Purpose:** Add PDF source material.

**Instructions:**

1. Open the documents or upload interface.
2. Select a PDF and optional title/author/collection.
3. Submit `POST /api/documents/upload`.
4. Review the returned document status and metadata.

**Expected output:** Uploaded document JSON with `documentId`, `title`, `status`, and `analysis`.

**Error handling:** Processing fallbacks may still return document success; missing files follow FastAPI validation behavior.

### Search and chat

**Purpose:** Retrieve and discuss relevant document context.

**Instructions:**

1. Supply `X-Session-ID`.
2. Submit a query to `/api/search`.
3. Optionally select document IDs or a collection.
4. Open chat and submit a query to `/api/chat/query` or `/api/chat/stream`.

**Expected output:** Search result arrays or chat answer/source JSON/SSE chunks.

**Error handling:** Empty search query returns an empty array; provider failures return route-specific errors or fallback responses.

### Role-based operations

| Role | Available actions | Restrictions |
|---|---|---|
| Public/session | Upload, search, chat, compare, delete session-owned documents | No authenticated identity |
| Registered user | Not implemented in active API | No verified route or middleware |
| Administrator | No verified active RBAC | No verified route or permission middleware |

### Common usage scenarios

**Scenario 1 â€” PDF review**

Upload a PDF, inspect generated analysis, search a concept, and ask the chat which document passages support an answer.

**Scenario 2 â€” URL source**

Submit a URL, wait for HTML text extraction and processing, then include the resulting document in search or chat.

### Ending a session

There is no verified authenticated logout. Use `/api/documents/session/clear` for a named session to remove associated documents and history. The `public` session is not cleared.

---

## 11. Project Highlights

### Engineering highlights

- **Staged PDF extraction:** pypdf â†’ PyMuPDF â†’ OCR â†’ Gemini Vision.
- **Session-scoped retrieval:** Document IDs are restricted to the current `X-Session-ID`.
- **Per-document vector collections:** ChromaDB collection names include document and embedding-dimension/version data.
- **Streaming chat:** Groq streaming is implemented through SSE.
- **Fallback-aware processing:** Providers, text extraction, analysis, and comparison include explicit fallback branches.

### Important implementation decisions

| Decision | Reason | Technical impact |
|---|---|---|
| FastAPI backend | Python AI and document ecosystem | Async routes and Pydantic integration |
| ChromaDB | Local persistent vector retrieval | Per-document collections and dimension checks |
| MongoDB | Flexible document metadata | Schema evolution and async Motor access |
| Session IDs instead of auth | Public course-project behavior | Simple isolation, not authenticated security |
| React/Vite and Express gateway | Modern frontend and local proxy | Separate frontend build/server concerns |

### Distinctive capabilities

Scholragx combines source ingestion, academic chunk metadata, provider fallback, and direct document-grounded chat. It is most distinctive when the extraction, embedding, and retrieval pipelines operate together, rather than as an isolated UI prototype.

### Engineering challenges

- Handling PDFs with different text-layer quality.
- Maintaining embedding dimensions when switching backends.
- Restricting search/chat to a session.
- Keeping fallback responses separate from successful provider output.
- Reconciling legacy modules and route field names.

### Implementation status summary

| Area | Status | Notes |
|---|---|---|
| Frontend routes | Implemented | Source-verified |
| FastAPI routes | Implemented | Source-verified |
| MongoDB integration | Implemented | External service unverified |
| ChromaDB retrieval | Implemented | Runtime unverified |
| Groq/Gemini providers | Implemented | Credentials and operation unverified |
| Authentication | Not implemented | Active API is open-access |
| Production deployment | Not verified | Local scripts only |

---

## 12. Technical Overview

### Project structure

```text
Scholragx/
â”œâ”€â”€ backend/
â”‚   â”œâ”€â”€ app/
â”‚   â”‚   â”œâ”€â”€ config/
â”‚   â”‚   â”œâ”€â”€ core/
â”‚   â”‚   â”œâ”€â”€ db/
â”‚   â”‚   â”œâ”€â”€ pipelines/
â”‚   â”‚   â”œâ”€â”€ routers/
â”‚   â”‚   â”œâ”€â”€ services/
â”‚   â”‚   â”œâ”€â”€ utils/
â”‚   â”‚   â””â”€â”€ main.py
â”‚   â”œâ”€â”€ tests/
â”‚   â”œâ”€â”€ requirements.txt
â”‚   â””â”€â”€ run.py
â”œâ”€â”€ frontend/
â”‚   â”œâ”€â”€ public/
â”‚   â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ server.ts
â”‚   â”œâ”€â”€ package.json
â”‚   â””â”€â”€ vite.config.ts
â”œâ”€â”€ scripts/
â”œâ”€â”€ Docs/
â”œâ”€â”€ Knowledge base/
â”œâ”€â”€ openapi.yaml
â”œâ”€â”€ start.bat
â”œâ”€â”€ start.sh
â”œâ”€â”€ .env.example
â””â”€â”€ README.md
```

### Module responsibilities

| Module | Responsibility | Main implementation |
|---|---|---|
| `frontend/src/App.tsx` | Public/application routes | React Router |
| `frontend/src/store/useAppStore.ts` | Persisted UI and chat state | Zustand |
| `frontend/server.ts` | Proxy, static serving, SQLite startup | Express |
| `backend/app/main.py` | Lifespan and router registration | FastAPI |
| `backend/app/routers/` | HTTP/SSE endpoints | FastAPI |
| `backend/app/pipelines/` | Processing, search, chat, analysis | Python async functions |
| `backend/app/services/` | Embeddings, retrieval, ingestion | Provider/storage services |
| `backend/app/config/database.py` | MongoDB connection | Motor |
| `backend/app/core/chroma_client.py` | ChromaDB collections | PersistentClient |

### Internal architecture

Routers are the HTTP boundary. Pipelines implement processing workflows. Services isolate embedding, retrieval, ingestion, cleanup, and provider operations. MongoDB and ChromaDB are separate persistence concerns.

### Data flow

PDF/URL/text data enters a router, passes through extraction/chunking, and is persisted into MongoDB and ChromaDB. Search and chat read session documents from MongoDB, retrieve vector chunks, and pass context to an AI provider.

### API interaction

The frontend uses Axios and relative API routes. Vite proxies `/api` to FastAPI in development; Express performs the same proxy in its gateway mode.

### Database interaction

Motor accesses MongoDB collections by attribute. ChromaDB uses persistent local storage and per-document collections. The SQLite gateway tables are independent of MongoDB application data.

### State and processing

Zustand persists UI preferences and chat session metadata locally. FastAPI uses async processing for storage and provider operations. Cleanup loops inspect stale named-session documents every 30 minutes in the lifespan task and exclude `public` documents.

### Configuration management

Pydantic Settings loads environment variables and a `.env` file from the backend working directory context. Vite reads frontend variables and Express reads Node environment variables. `.env.example` provides safe variable names and placeholders.

### Important implementation constraints

- MongoDB and provider credentials are external dependencies.
- OCR requires system binaries.
- Public/session isolation is not account authentication.
- Legacy and active route modules coexist.
- Placeholder/fallback behavior must not be interpreted as successful AI analysis.

---

## 13. Security and Reliability

### Authentication

No active login or token issuance was verified in the FastAPI routes. API-key CRUD records exist but are not connected to middleware identified by source inspection.

### Authorization

The only implemented access concept is session filtering through `X-Session-ID` or the `public` fallback. This is application isolation, not cryptographically authenticated authorization.

### Input validation

FastAPI Pydantic and route-level checks validate several payload fields. URL/text/document requirements return HTTP 400. Document IDs and list types are checked in comparison/search/chat logic.

### Secret management

Provider and database credentials are intended to come from environment variables. `.env` files are ignored. No real credentials should be committed.

### Data protection

MongoDB data is expected to be isolated by session fields; Chroma collections are per document; local uploads use document UUID filenames. HTTPS, encryption-at-rest, and managed security controls are deployment decisions rather than repository implementation.

### Error handling

The backend logs startup, processing, provider, and cleanup failures. HTTP errors use FastAPI status/detail behavior. Some routes return fallback content or error text to continue processing.

### Dependency security

The repository has pip/npm manifests but no verified automated dependency-security workflow or lock audit. Security review is therefore a manual and deployment-time responsibility.

### Reliability considerations

- MongoDB/Redis startup failures are caught and logged.
- Provider calls include fallback handling.
- ChromaDB validates collection dimensions.
- PDF text extraction has multiple fallbacks.
- Session cleanup has a recurring lifespan loop.

### Known limitations

- No account authentication or RBAC.
- No formal rate limiting.
- Session IDs are client-provided.
- Upload size and MIME allowlists are not explicit in route source.
- Placeholder analysis and comparison are not real provider results.
- End-to-end provider, MongoDB, Redis, and deployment behavior is not verified by source alone.

---

## 14. Testing and Deployment

### Testing strategy

Backend tests use FastAPI `TestClient` and pytest fixtures that mock MongoDB, Redis, chat/search pipelines, provider clients, and ChromaDB. Test coverage is concentrated on root/health/chat and route behavior, with several legacy test modules requiring review.

### Test inventory

| Test area | Framework or method | Coverage | Verification status |
|---|---|---|---|
| Health/root | pytest/TestClient | Basic app responses | Source present |
| Chat query/history | pytest mocks | Mock answer/history | Source present |
| Document routes | pytest mocks | Upload/list/delete scenarios | Partial/stale modules |
| Search pipeline | pytest mocks | Basic mocked behavior | Partial |
| Frontend build | npm/Vite | Bundle compilation | Not claimed as verified in source alone |
| Frontend lint | TypeScript compiler | Static type check | Not claimed as verified in source alone |

### Execute tests

```bash
cd backend
pytest
```

### Build verification

```bash
cd frontend
npm run lint
npm run build
```

### CI/CD

No verified GitHub Actions workflow or other CI/CD configuration was identified in the repository snapshot.

### Deployment architecture

The repository contains local startup scripts for FastAPI and Vite/Express, plus an Nginx configuration. It does not provide verified Docker, Kubernetes, Terraform, or hosted production infrastructure automation.

### Deployment procedure

1. Configure backend and frontend environment variables.
2. Provision MongoDB and optional Redis.
3. Start FastAPI on the configured host and port.
4. Build or run the Express/Vite frontend.
5. Verify `/health`, `/docs`, and frontend `/api` connectivity.

### Operational verification

The basic health endpoint is `GET /health`. The frontend and API proxy should be checked at their configured local or hosted ports. Provider and database integrations require external runtime checks.

### Deployment limitations

Local startup scripts, an Nginx file, and OpenAPI documentation do not establish a verified production deployment.

---

## 15. Future Improvements

### Planned technical improvements

1. **Verified authentication:** Add account registration/login and enforce authorization consistently.
2. **Test modernization:** Align legacy test modules with active routers and verify external-service mocks.
3. **Queue workflow:** Implement and verify a Redis/ARQ worker for processing.
4. **Deployment automation:** Add reproducible container and environment configuration only after infrastructure decisions are made.

### Architecture improvements

Consolidate legacy and active chat/document modules, normalize frontend/backend field names, and separate session IDs from public fallback behavior.

### Feature improvements

Add true collaborative workspaces, citation export, stronger collection management, and fully backgrounded document analysis.

### Testing improvements

Add route integration tests, real PDF fixtures, OCR fixtures, API contracts, frontend component tests, and visual-regression tests.

### Security improvements

- Implement authentication and authorization.
- Restrict upload size and accepted MIME types.
- Add rate limiting.
- Use secure secret storage.
- Add dependency auditing and CI checks.
- Replace client-provided session IDs with server-issued session state if user isolation is required.

### Lessons Learned

This semester project taught the team that a complete application requires more than individual AI, frontend, and database concepts. It requires integration across text extraction, vector dimensions, API contracts, browser state, external credentials, and fallback behavior.

The repository demonstrates practical experience with PDF processing, RAG, MongoDB, ChromaDB, provider APIs, React state, and FastAPI routing. It also demonstrates the importance of distinguishing implemented source behavior from operationally verified functionality.

---

## 16. Skills Demonstrated

### Technical skills

| Skill | Application in this project | Evidence |
|---|---|---|
| FastAPI development | API routers, lifecycle, SSE, validation | `backend/app/main.py`, `backend/app/routers/` |
| React/TypeScript | Route shell and research UI | `frontend/src/App.tsx`, `frontend/src/` |
| RAG engineering | Chunking, embeddings, retrieval, prompt context | `backend/app/pipelines/` |
| MongoDB/Motor | Async metadata persistence | `backend/app/config/database.py` |
| ChromaDB | Per-document vector storage | `backend/app/core/chroma_client.py` |
| PDF/OCR processing | Multi-stage text extraction | `backend/app/pipelines/ml_process.py` |

### Engineering skills

- Full-stack service integration.
- Session-scoped data filtering.
- Provider fallback and error handling.
- Frontend state and route design.
- Document processing and vector retrieval.
- Repository documentation and implementation-status analysis.

### Problem-solving

The code addresses document formats and provider failures through staged extraction and provider fallbacks. It uses chunk overlap and per-document collections to make large documents retrievable. It separates vector storage from flexible MongoDB metadata and marks placeholders independently from AI-generated output.

### Practical development experience

The repository demonstrates integration of a TypeScript gateway, React frontend, FastAPI service, local and remote embeddings, multiple databases, provider APIs, and multipart/document workflows.

---

## 17. Author Profile

### Project author

**TheOrionGD**

The repository owner is TheOrionGD. This README does not infer employment, qualifications, or responsibilities beyond the repository evidence.

### Profiles

- GitHub: [https://github.com/TheOrionGD](https://github.com/TheOrionGD)
- LinkedIn: [https://www.linkedin.com/in/theoriongd/](https://www.linkedin.com/in/theoriongd/)

### Project contribution

TheOrionGD is the repository owner and maintainer, identified through Git and repository configuration. Individual commit-level contributor responsibilities were not extrapolated beyond verified repository data.

### Repository contributors

| Contributor | GitHub | Repository role |
|---|---|---|
| TheOrionGD | [github.com/TheOrionGD](https://github.com/TheOrionGD) | Admin, accepted |
| GRISH-SWIZZ | [github.com/GRISH-SWIZZ](https://github.com/GRISH-SWIZZ) | Write, accepted |
| Hariprakash1000 | [github.com/Hariprakash1000](https://github.com/Hariprakash1000) | Write, accepted |

---

## 18. License and Acknowledgements

### License

This project is distributed under the **MIT License**.

See the [LICENSE](LICENSE) file for complete licensing terms.

### Third-party acknowledgements

| Resource | Purpose | Attribution or license |
|---|---|---|
| React/Vite ecosystem | Frontend UI and build | Dependency licenses apply |
| FastAPI/Pydantic/Uvicorn | Backend API and settings | Dependency licenses apply |
| MongoDB/Motor | Document metadata | Dependency/licenses apply |
| ChromaDB | Persistent vector retrieval | Dependency/license applies |
| Groq/Gemini APIs | Provider-generated analysis/chat | Provider terms apply |
| LangChain text splitters | Document chunking | Dependency/license applies |
| Sentence Transformers | Local embeddings | Model/license terms apply |

### Assets and references

- Repository screenshots in `frontend/src/assets/`.
- Project logo in `frontend/public/logo.png` and `LOGO .png`.
- Presentation and report assets in `Docs/`.
- Configuration and route evidence from `backend/`, `frontend/`, and `openapi.yaml`.

### Final note

Scholragx is an implementation-focused semester project with functioning source modules and external integrations that require local credentials and services. It should be described as a course project with partial/unverified runtime integrations, not as a fully audited production platform.

---

<p align="center">
  <sub>Powered by FastAPI Â· React Â· MongoDB Â· ChromaDB Â· Developed and maintained by <a href="https://github.com/TheOrionGD">TheOrionGD</a></sub>
</p>

<p align="center">
  <sub>Part of TheOrionGD Product Line Â· Scholragx</sub>
</p>

---

## Academic Course Context

This project was built for the following academic course/milestone:

| Field | Details |
|---|---|
| **Semester** | SEM-6 |
| **Course Code** | `CGI1354` |
| **Course Name** | Building RAG based solutions |
| **Credits** | 3 |
| **Result / Status** | A (Pass) |

---

## 19. Academic Course Mapping

This project was developed as part of the academic coursework undertaken during the Bachelor of Engineering in Computer Science and Engineering.

| Academic Detail | Information |
|---|---|
| Semester | SEM-6 |
| Course Code | CGI1354 |
| Course Name | Building RAG Based Solutions |
| Project Directory | Scholragx |

### Academic Context

Scholragx is a direct implementation of **Building RAG Based Solutions (`CGI1354`)**, featuring multi-source document ingestion (PDF, URL, text), overlapping text chunking, Sentence Transformers / Gemini embeddings, ChromaDB vector storage, and Groq/Gemini retrieval-augmented chat.

### Concepts Applied

- Document Ingestion and Chunking (`pypdf`, PyMuPDF, OCR, and Gemini Vision fallbacks with overlap chunking)
- Vector Embeddings and Retrieval (per-document ChromaDB collections for session-scoped semantic search)
- Retrieval-Augmented Generation (grounded Q&A chat and document comparison via Groq and Gemini)
