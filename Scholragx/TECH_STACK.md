# Technology Stack — Scholragx

## 1. Frontend

| Technology | Version evidence | Purpose | Status |
|---|---|---|---|
| React | `^19.2.4` | UI components | Implemented |
| TypeScript | `~5.8.2` | Typed application code | Implemented |
| Vite | `^8.0.8` | Development/build tooling | Implemented |
| Tailwind CSS | `^4.2.1` | Styling | Implemented |
| React Router DOM | `^7.13.1` | Routes | Implemented |
| Zustand | `^5.0.11` | Client state persistence | Implemented |
| Axios | `^1.15.0` | HTTP calls | Implemented |
| TanStack React Query | `^5.90.21` | Server-state dependency | Configured dependency; usage not verified across all screens |
| Framer Motion | `^12.36.0` | Animations | Implemented |
| Express | `^5.2.1` | Frontend gateway and static server | Implemented |
| better-sqlite3 | `^12.9.0` | Local gateway cache/schema | Initialized; primary app data remains MongoDB |
| Vite proxy | Configured | `/api` to FastAPI | Implemented |

## 2. Backend

| Technology | Evidence | Purpose | Status |
|---|---|---|---|
| Python | Source/runtime scripts | Application language | Implemented |
| FastAPI | `backend/requirements.txt` | REST and SSE API | Implemented |
| Uvicorn | `backend/requirements.txt` | ASGI server | Implemented |
| Pydantic/Pydantic Settings | Requirements and config | Validation/settings | Implemented |
| Motor | Requirements | Async MongoDB | Implemented |
| python-multipart | Requirement | Multipart upload | Implemented |
| Redis/arq | Requirements and startup | Redis/arq configuration | Configured; operational use unverified |

## 3. Data and vector storage

| Technology | Purpose | Status |
|---|---|---|
| MongoDB Atlas or MongoDB URI | Primary metadata and chat storage | Implemented through Motor; external availability unverified |
| ChromaDB persistent client | Per-document embeddings | Implemented |
| SQLite/better-sqlite3 | Frontend gateway local cache and startup tables | Implemented as local cache; not primary document storage |

SQLite tables initialized in `frontend/server.ts` are `documents`, `users`, and `metrics`.

## 4. Document processing

- pypdf
- PyMuPDF/fitz
- pdf2image
- pytesseract
- LangChain text splitters
- BeautifulSoup4 and HTTPX

The PDF chain is pypdf → PyMuPDF → OCR → Gemini Vision. Availability of each fallback is environment-dependent.

## 5. AI and embeddings

| Integration | Package | Status |
|---|---|---|
| Groq | `groq` | Used by chat/comparison code; key must be configured |
| Google Gemini | `google-genai` | Used for analysis and vision; key must be configured |
| Sentence Transformers | `sentence-transformers` | Default local embedding backend |
| Hugging Face Hub | `huggingface_hub` | Token support present |
| OpenAI/Anthropic packages | Requirements | Installed dependencies; active provider usage was not verified |

Default local embedding model: `sentence-transformers/all-MiniLM-L6-v2`, with 384 dimensions. Gemini embedding mode is configurable.

## 6. Security and utility libraries

- python-dotenv
- bcrypt/passlib
- PyJWT/itsdangerous
- aiofiles
- email-validator
- pytest/pytest-asyncio

No active JWT login middleware was found in the FastAPI route set. Password and API-key libraries do not by themselves prove authentication is implemented.

## 7. External integrations

- MongoDB URI
- Redis URI
- Groq API
- Gemini API
- Hugging Face token
- Optional URL retrieval

Razorpay and Stripe names are absent from the active application source and were removed from the utility scripts. They are not documented as operational integrations.

## 8. Build and commands

Backend: `pip install -r requirements.txt`, `uvicorn app.main:app --reload --host 127.0.0.1 --port 2022`.

Frontend: `npm install`, `npm run dev`, `npm run lint`, `npm run build`, `npm run preview`.

No Dockerfile or Compose file was identified in the repository snapshot.

For configuration names, see [.env.example](.env.example). For architecture, see [ARCHITECTURE.md](ARCHITECTURE.md).
