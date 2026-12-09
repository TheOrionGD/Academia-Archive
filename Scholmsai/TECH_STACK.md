# Technology Stack

## Languages

| Technology | Version | Purpose | Verification |
|---|---|---|---|
| TypeScript | ~5.8.2 | Frontend components and services | `package.json` |
| JavaScript (ES modules) | Runtime-dependent | Express server and Mongoose models | `server/*.js` |
| HTML | Browser | Vite entry document | `index.html` |

## Frontend

| Technology | Version | Purpose |
|---|---|---|
| React | 19.2.0 | UI components and state |
| React DOM | 19.2.0 | Browser rendering |
| Vite | 6.2.0 | Dev server and build |
| `@vitejs/plugin-react` | 5.0.0 | React/JSX Vite integration |
| Recharts | 3.4.1 | Dashboard charts |
| Tailwind CSS via CDN | Not pinned in repository | Utility classes loaded by `index.html` |

There is no local Tailwind dependency or Tailwind configuration file.

## Backend

| Technology | Version | Purpose |
|---|---|---|
| Node.js | Not pinned | JavaScript runtime |
| Express | 5.2.1 | REST server |
| Mongoose | 9.1.3 | MongoDB schemas and operations |
| dotenv | 17.2.3 | Environment loading |
| CORS | 2.8.5 | CORS middleware |
| body-parser | 2.2.2 | JSON request parsing |

## Database

MongoDB is supported through Mongoose. The server uses `MONGODB_URI` for Atlas and falls back to `LOCAL_MONGODB_URI` or `mongodb://127.0.0.1:27017/smartlms`.

Browser `localStorage` is used for offline fallback; it is not a database technology.

## Authentication

No authentication library or server-issued session is configured. Login compares plaintext demo fields in frontend state. [SECURITY.md](SECURITY.md) documents the limitation.

## AI and external integrations

| Integration | Package/version | Status |
|---|---|---|
| Google Gemini text/JSON/audio/live | `@google/genai` 1.29.0 | Implemented in source; operationally key-dependent |
| MongoDB Atlas | External URI | Configured; operationally optional |
| MongoDB local server | External local service | Configured fallback |

## Build tools

| Tool | Configured command |
|---|---|
| npm | `npm install` |
| Vite dev | `npm run dev` |
| Vite build | `npm run build` |
| Vite preview | `npm run preview` |
| Backend | `node server/server.js` |

No lint, format, test, or CI scripts are configured.

## Infrastructure and deployment

No Dockerfile, cloud deployment manifest, GitHub Actions workflow, process manager, or reverse proxy configuration is present. Local Vite and Node processes are the only documented deployment method.

## Configured versus verified

- Configured: MongoDB variables, Express port, Gemini key, Vite port.
- Implemented but unverified: Gemini live/audio/text calls.
- Implemented and source-verifiable: localStorage fallback and REST CRUD routes.
- Not configured: test framework, CI/CD, containerization, migrations, production authentication.
