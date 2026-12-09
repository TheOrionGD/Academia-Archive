# Technology Stack — Worldekov Ecosphere

This inventory describes the active source tree and manifests. A dependency's presence does not prove that the related integration runs successfully.

## Languages and runtimes

| Technology | Declared version | Responsibility |
|---|---|---|
| TypeScript | `^5.7.3` | Next.js client, route handlers, configuration |
| JavaScript | Node.js runtime | Electron and client scripts |
| Java | 17 | Spring Boot API gateway |
| Spring Boot | 4.0.7 | REST gateway, security configuration, MongoDB access |
| Python | `==3.11.*` | FastAPI ML gateway |
| FastAPI | `>=0.100.0` | ML/OCR HTTP service |
| CSS | Tailwind CSS `^4.0.0` plus project CSS | Client styling |

The current frontend package is `WorldekovCLIENT/package.json` version 1.0.6. `WorldekovReactClient/` is absent from the current worktree; its Vite manifest is not part of the active checkout and is not described as an active client.

## Frontend

| Technology | Manifest version | Purpose |
|---|---|---|
| Next.js | `^15.1.7` | App Router, server routes, standalone build |
| React / React DOM | `^19.0.0` | UI rendering |
| TypeScript | `^5.7.3` | Static typing |
| Tailwind CSS | `^4.0.0` | Utility styling |
| ESLint | `^9.21.0` | Linting |
| Recharts | `^2.15.1` | Charts |
| Three.js | `^0.174.0` | 3D rendering dependency |
| Motion | `^12.4.7` | Animation |
| Lucide React | `^0.475.0` | Icons |
| MongoDB Node driver | `^7.5.0` | Server-side MongoDB access |
| Google GenAI / Groq SDK | `^2.4.0` / `^1.5.0` | Optional external AI provider calls |
| Tesseract.js | `^7.0.0` | Browser/client OCR dependency |
| Electron | `^44.5.1` | Desktop shell |
| Capacitor | `^8.5.3` | Android/web-container integration |

## Backend services

### Spring Boot gateway

`WorldekovServices/sb-gateway/pom.xml` declares Java 17 and Spring Boot 4.0.7. Dependencies include Spring Web, Security, Validation, Actuator, Spring Data MongoDB, Springdoc OpenAPI 2.6.0, JWT libraries, MinIO, Bucket4j, and Spring Boot Test/Testcontainers. The repository contains a Dockerfile and Maven Wrapper.

### FastAPI ML gateway

`WorldekovServices/ml-gateway/pyproject.toml`, `requirements.txt`, and `uv.lock` describe Python dependencies, including FastAPI, Uvicorn, Pydantic, XGBoost, scikit-learn, OR-Tools, HTTPX, Pillow, pytesseract, and pytest. Endpoint modules also import `pandas` and `numpy`; neither is directly declared in the current `pyproject.toml` or `requirements.txt`. Resolve this manifest gap before relying on reproducible installation.

Tesseract OCR requires its external executable in addition to the Python package. OR-Tools optimization requests the SCIP solver by name; solver availability must be checked in the target runtime.

## Database and authentication

- **Database:** MongoDB through the Node driver and Spring Data MongoDB. No migration tool or single canonical schema was found.
- **Authentication code:** client-side session storage/cookie logic and Spring JWT-related classes/filter. The login path does not verify passwords and should not be treated as secure authentication.
- **Authorization:** Spring Security protects most gateway routes; method-level role checks are selective. The Next.js middleware excludes `/api` routes, so handlers need their own checks.

See [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md), [API_DOCUMENTATION.md](API_DOCUMENTATION.md), and [SECURITY.md](SECURITY.md).

## External APIs and integrations

| Integration | Source/configuration evidence | State |
|---|---|---|
| MongoDB | `MONGODB_URI`, service property configuration, driver/repositories | Implemented in selected paths; requires operator configuration |
| Gemini | `GEMINI_API_KEY`, Google GenAI SDK | Optional call paths; not runtime-verified |
| Groq | `GROQ_API_KEY`, Groq SDK | Optional call paths; not runtime-verified |
| Brevo | `BREVO_API_KEY`, `BREVO_SENDER_EMAIL` | Email API call path present; not runtime-verified |
| OpenWeather | `OPENWEATHER_API_KEY` / public key fallback | Weather route present; not runtime-verified |
| ML gateway | `ML_SERVICE_URL`, internal-service header | FastAPI and proxy code present; not end-to-end verified |
| MinIO | `minio.url`, `minio.access.key`, `minio.secret.key` properties | Configuration class present; usage/deployment unverified |

Do not treat a configured URL or SDK as evidence that the remote service is available. See [.env.example](.env.example).

## Build, packaging, and deployment tools

| Tool | Repository location | Use |
|---|---|---|
| npm / lockfile | `WorldekovCLIENT/` | Install, lint, build, and run the Next.js app |
| Maven Wrapper | `WorldekovServices/sb-gateway/` | Build and run the Spring gateway |
| uv lock / pip requirements | `WorldekovServices/ml-gateway/` | Python dependency resolution |
| Gradle Wrapper | `WorldekovCLIENT/android/` | Android packaging |
| Electron Builder | Client package manifest | Windows desktop packaging configuration |
| Docker | Spring service Dockerfile | Container build for Spring gateway |
| GitHub Actions Pages | `.github/workflows/deploy-pages.yml` | Currently targets the absent `WorldekovReactClient/` path |

No root orchestration stack or verified deployment workflow for the active Next.js app and FastAPI service was found.

## Commands declared by the active client

Run from `WorldekovCLIENT/`:

```text
npm ci
npm run dev
npm run build
npm run start
npm run lint
npm run audit:contrast
npm run android:sync
npm run android:build
```

The client also declares Electron and Android release commands; signing and Android build prerequisites apply. These commands are manifest entries, not claims of successful builds.

## Verification state

No frontend test files, Java test source files, or Python test files were found in the current source tree. Test dependencies are present in Java and Python manifests. Build, integration, and deployment success are not asserted here.

Related documentation: [README.md](README.md), [ARCHITECTURE.md](ARCHITECTURE.md), [CONTRIBUTING.md](CONTRIBUTING.md), and [TASK.md](TASK.md).
