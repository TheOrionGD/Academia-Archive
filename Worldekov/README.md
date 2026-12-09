<table align="center" width="100%">
  <tr>
    <td align="center" style="border: 2px solid #C9A227; padding: 28px; background-color: #414A4C;">
      <h1 align="center"><strong>Worldekov Ecosphere</strong></h1>
      <p align="center">
        <em>A sustainability decision-support concept spanning household, campus, and regional workflows.</em>
      </p>
    </td>
  </tr>
</table>

---

<p align="center">
  <img src="figures/B.2%20Spatial%20Canvas%20Home.png" alt="Worldekov Ecosphere â€” application preview" width="100%" />
</p>

<p align="center">
  [![License](https://img.shields.io/badge/License-MIT-C9A227?style=flat-square)](LICENSE)
  [![Status](https://img.shields.io/badge/Status-Prototype-C0C0C0?style=flat-square)]()
  [![Technology](https://img.shields.io/badge/Built%20With-TypeScript-D4AF77?style=flat-square)]()
</p>

<p align="center">
  <strong>A multi-role environmental operations prototype with a Next.js client, a Spring Boot API gateway, and a FastAPI ML service.</strong>
</p>

---

## 1. Project Title and Tagline

### Worldekov Ecosphere

Worldekov Ecosphere is a sustainability and environmental decision-support project. Its current codebase brings together user-facing dashboards, a Java API gateway, and a Python service containing forecasting, anomaly-detection, optimization, and OCR endpoints. The screens and data model are organized around household, student, department, institution, regional, audit, MLOps, and platform-administration roles.

The repository is a software prototype rather than a verified production service. Several screens and endpoints are backed by seeded or simulated data, and the authentication implementation is not suitable for protecting real accounts. See [Security and Reliability](#13-security-and-reliability) and [Implementation status summary](#implementation-status-summary) before using it with real data.

**Tagline:** Sustainability operations and decision support across households and institutions.

| Project information | Details |
|---|---|
| Project name | Worldekov Ecosphere |
| Project category | Full-stack web application and service prototype |
| Primary domain | Environmental sustainability and operations decision support |
| Development status | Prototype; integrations and security are not production-verified |
| Primary language | TypeScript |
| Main framework | Next.js 15 / React 19 |
| Repository | [TheOrionGD/Worldekov](https://github.com/TheOrionGD/Worldekov) |
| License | MIT |

### Project identity

Worldekov is distinguished by its multi-persona workflow model and its combination of dashboard, governance, and ML-oriented modules in one repository. The active web client is `WorldekovCLIENT/`; it is accompanied by a Spring Boot gateway and a FastAPI service. Electron and Capacitor configuration is also present for desktop and Android shells.

The intended environment is an organization or campus sustainability setting, with interfaces for household users, students, department and institution staff, regional administrators, auditors, MLOps operators, and platform administrators. The role names and screens express the intended product model; they should not be interpreted as proof that production-grade authorization or integrations are in place.

This repository therefore represents a web application and two backend services, with desktop/mobile wrapper configuration. It is not a standalone ML library or a verified deployed product.

### Project objectives

1. Provide a common interface for sustainability activities and operational indicators across different user roles.
2. Present household, student, department, institution, and regional dashboards and workflows.
3. Offer experimental forecasting, anomaly-detection, optimization, OCR, and AI-assisted capabilities through application and service endpoints.
4. Keep web-client, API-gateway, and ML-service responsibilities in separate components that can be configured independently.

---

## 2. Visual Showcase

### Primary application preview

![Worldekov spatial canvas home screen](figures/B.2%20Spatial%20Canvas%20Home.png)

*Figure 1: Repository-provided spatial canvas home-screen image. It illustrates the interface concept and is not evidence of a live deployment.*

### Additional visual references

| Preview | Description |
|---|---|
| ![Login screen](figures/B.1%20Login%20Page.png) | Login and role-selection screen concept. |
| ![Institution dashboard](figures/B.3%20Institution%20Executive%20Dashboard.png) | Institution-level executive dashboard concept. |
| ![Department verification queue](figures/B.4%20Department%20Verification%20Queue.png) | Department proof-review workflow concept. |
| ![Auditor ledger](figures/B.5%20Auditor%20Redacted%20Ledger.png) | Auditor-facing redacted-ledger screen concept. |
| ![MLOps model registry](figures/B.6%20MLOps%20Model%20Registry%20and%20Pareto%20Curve.png) | MLOps model registry and optimization visualization concept. |
| ![Student digital twin](figures/B.7%20Student%20Digital%20Twin%20Dashboard.png) | Student dashboard concept. |
| ![Household dashboard](figures/B.8%20Household%20Dashboard.png) | Household dashboard concept. |
| ![Admin and regional dashboards](figures/B.9%20Admin%20and%20Regional%20Dashboards.png) | Platform administration and regional dashboard concepts. |
| ![AI omnibar](figures/B.10%20Groq%20AI%20Omnibar.png) | AI assistant/omnibar concept. |

### Architecture preview

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#C0C0C0', 'primaryTextColor': '#414A4C', 'primaryBorderColor': '#C9A227', 'lineColor': '#C9A227', 'secondaryColor': '#D4AF77', 'tertiaryColor': '#F8F6F0', 'background': '#F8F6F0'}}}%%
flowchart LR
    Browser["Browser user"] --> Next["Next.js client and route handlers"]
    Electron["Electron shell"] --> Next
    Android["Capacitor Android shell"] --> Next
    Next --> Mongo["MongoDB"]
    Next --> Providers["Configured external providers\n(LLM, email, weather)"]
    Browser --> Spring["Spring Boot gateway"]
    Next --> Spring
    Spring --> Mongo
    Spring --> ML["FastAPI ML gateway"]
    ML --> Models["Forecast, anomaly,\noptimization and OCR code"]

    classDef gold fill:#414A4C,stroke:#C9A227,stroke-width:2px,color:#F8F6F0
    classDef silver fill:#C0C0C0,stroke:#414A4C,stroke-width:1px,color:#414A4C
    classDef highlight fill:#D4AF77,stroke:#C9A227,stroke-width:2px,color:#414A4C
    class Browser,Electron,Android,Next,Spring,ML gold
    class Mongo silver
    class Providers,Models highlight
```

*Figure 2: High-level view based on the client configuration and service code. The wrappers load a web application URL; deployed services, provider credentials, and end-to-end integrations have not been independently verified.*

### Visual asset information

- Main interface: role-oriented dashboards and a spatial/environmental overview.
- Navigation: Next.js App Router routes are grouped by user persona and operational area.
- Primary workflow: user activity or an operational request is presented in the client, then may be sent to a Next.js route handler or the Spring gateway; selected ML work is delegated to FastAPI.
- Responsive behavior: the client uses responsive layout classes, and a Capacitor Android project is configured. A complete device-by-device responsive or native-app validation has not been performed.
- Design characteristics: dark backgrounds, green sustainability accents, dashboard cards, charts, and animation-oriented UI dependencies.

The images above are checked-in figures. They are illustrative references, not generated screenshots of a running production system.

---

## 3. About the Project

### Project overview

The project combines a Next.js 15 and React 19 client, a Java 17 / Spring Boot gateway, and a Python 3.11 / FastAPI ML gateway. The client includes routes for eight broad personas and a range of related sustainability workflows. The Spring service contains MongoDB-backed repositories and REST controllers for common, user, student, department, institution, region, audit, MLOps, and administrative areas. The ML service exposes API endpoints for forecasting, anomalies, optimization, OCR, model operations, and related functions.

The motivation expressed by the product structure is to bring sustainability reporting, participation, review, and operational analytics into a shared interface. The actual implementation is mixed: some endpoints persist data, while other screens and service paths use example, in-memory, or simulated data. The presence of a screen, model name, metric, or API route does not establish that the corresponding capability is fully integrated or operationally validated.

### Problem statement

Sustainability information and workflows are often represented in separate reporting, participation, and operations tools. The project explores how household and campus-oriented metrics, task review, role-specific dashboards, and analytical services could be surfaced through a shared application.

The repository does not include evidence sufficient to quantify the real-world impact of the current application or to verify the accuracy of sustainability measurements. It should be treated as an implementation and product-design prototype.

### Proposed solution

The client provides role-specific pages and API route handlers. The Spring gateway exposes REST endpoints and MongoDB repositories for domain records, and includes proxying to the ML service. The FastAPI service implements selected data-processing operations. Some client routes also integrate directly with external APIs, such as configured language-model providers, email delivery, or weather data.

The main code paths are:

1. A user opens the web client or a configured desktop/mobile shell.
2. The Next.js application renders a public page or a persona-oriented dashboard.
3. Client actions call a Next.js route handler or the configured Spring gateway.
4. Gateway or route-handler code reads or updates MongoDB records, invokes a configured external service, or forwards a supported request to FastAPI.
5. The client renders the returned data or an application-defined fallback.

Not every screen follows this full path; some views use local state, sample values, or simulated responses.

### Target audience

| Audience | Requirement | Relevant functionality |
|---|---|---|
| Household users | View and manage personal sustainability-related activity | Household dashboard, goals, devices, reports, forecasts, and optimization pages |
| Students and department staff | Submit and review sustainability actions | Student challenges and history; department verification and escalation pages |
| Institutions and regional authorities | Review aggregated operations and coordinate programs | Institution, regional, domain, benchmark, and reporting pages |
| Auditors and MLOps operators | Inspect governance and model-oriented information | Audit pages, model cards, fairness reports, model registry, and MLOps screens |
| Platform administrators | Configure or inspect platform-level controls | Admin pages for audit logs, access grants, feature flags, broadcasts, and telemetry |

These are intended personas in the product. Real access permissions and the reliability of the data shown must be assessed separately.

### Project scope

**Included in the current implementation**

- Next.js web client with persona-oriented pages and route handlers.
- Spring Boot REST gateway with domain controllers, MongoDB repositories, JWT-related code, and an ML proxy.
- FastAPI service with implemented endpoint code for selected analytical and document-processing functions.
- Electron desktop and Capacitor Android configuration.
- Repository screenshots and project documentation.

**Partially implemented**

- Authentication, role selection, and authorization: interfaces and token-related code exist, but password authentication and server-enforced role authorization are incomplete or unsafe for real accounts.
- Persistence and service integration: MongoDB access is implemented in parts of the stack, while other paths use fallbacks, in-memory data, seeded examples, or simulated values.
- AI and ML operations: some algorithms and provider integrations are present, but not every route performs real inference or has validated external-service connectivity.
- Cross-platform packaging and deployment: build configuration exists, but an end-to-end release or production deployment is not verified.

**Outside the current implementation**

- A verified, production-secure identity provider and account lifecycle.
- Confirmed connections to physical meters, building-control systems, or IoT hardware.
- Independently validated carbon, energy, forecasting, or anomaly measurements.
- A production deployment with documented service-level objectives, backups, and operational monitoring.

### Current implementation status

The project has substantial interface and service code, but maturity varies by feature. The repository has no discovered frontend test suite, no Java test source files, and no Python test files. The ML service declares pytest as a dependency, and the Java gateway includes test dependencies, but test coverage is not evidenced by tests in the current tree. The README therefore describes code presence and known behavior, not a passed system-wide verification.

---

## 4. Why This Project Matters

### Practical problem

Environmental and sustainability work can involve different data owners and workflows: household activity, student participation, facilities operations, institutional reporting, and independent review. A shared application could make it easier to follow those workflows and present related information together.

### Existing challenges

1. **Fragmented operational context:** Household, campus, and regional information may be represented in different systems or formats.
2. **Different user responsibilities:** Students, reviewers, facilities staff, auditors, and administrators need different views and actions.
3. **Data quality and trust:** Sustainability claims and model output need traceable source data and validation; a dashboard alone does not provide that assurance.

### Project approach

The codebase uses role-oriented routes and separate service layers to explore a unified workflow. Next.js handles the web experience and several application APIs. Spring Boot provides domain-oriented REST controllers and persistence repositories. FastAPI hosts selected analytical endpoints. The separation gives components distinct responsibilities, though the repository does not yet demonstrate complete end-to-end integration or production operations.

### Expected benefits

| Area | Expected benefit | Implementation evidence |
|---|---|---|
| Role-specific workflows | Put relevant actions and information in persona-oriented screens | App Router pages for household, student, department, institution, region, audit, MLOps, and admin areas |
| Analytical assistance | Explore forecasts, anomaly signals, and ranked actions | FastAPI forecast, anomaly, and optimization endpoint code |
| Review and governance | Provide places to review submissions and inspect administrative information | Verification, audit, access-grant, and governance routes and controllers |
| Service separation | Keep web UI, general API, and ML processing in separate components | `WorldekovCLIENT/`, `WorldekovServices/sb-gateway/`, and `WorldekovServices/ml-gateway/` |

### Limitations and practical considerations

The repository contains seeded and simulated data, and some service functions return simulated telemetry or fallback output. External API availability and credentials are environment-dependent. Authentication and access control are not production-ready. No evidence in the repository establishes that model metrics, environmental calculations, fairness claims, or operational measurements have been independently audited. Do not use the project as an authoritative source for compliance, safety-critical control, or financial decisions.

---

## 5. Key Features

### Feature 01 â€” Multi-persona sustainability dashboards

**Purpose:** Present different sustainability-related views for the roles represented by the application.

**Description:** The client contains household/user, student, department, institution, regional, audit, MLOps, and administrator pages. Dashboard routes include metrics, history, challenges, reports, and administrative screens.

**How it works:**

1. The Next.js App Router resolves a role-specific route.
2. Shared context and page components render persona-oriented navigation and content.
3. Pages request data from route handlers or gateway services where implemented; other screens may display local or seeded content.

**Technical implementation:** Next.js App Router, React, TypeScript, shared context, and dashboard components in `WorldekovCLIENT/app/` and `WorldekovCLIENT/components/`.

**User benefit:** Offers a single prototype interface for several sustainability-related roles.

**Implementation status:** Implemented as UI routes; data backing and access behavior vary by page and are not end-to-end verified.

### Feature 02 â€” Household and student activity workflows

**Purpose:** Represent individual or student participation in sustainability goals and challenges.

**Description:** User and student route groups include dashboards, digital-twin pages, goals, devices, forecasts, optimization, reports, rewards, history, challenges, and academic projects.

**How it works:**

1. A user navigates to a household or student page.
2. The page displays relevant activity, status, or form controls.
3. Implemented actions may call client APIs or the Spring gateway; some use local/demo data.

**Technical implementation:** Next.js pages under `WorldekovCLIENT/app/user/` and `WorldekovCLIENT/app/student/`; Spring controllers and repositories under the corresponding gateway packages.

**User benefit:** Makes individual and campus participation workflows visible in the same product concept.

**Implementation status:** Partially implemented; do not assume every page persists or verifies real-world activity.

### Feature 03 â€” Department and institution review

**Purpose:** Support review and coordination workflows for organizational roles.

**Description:** Department and institution pages include verification queues, onboarding requests, escalations, challenges, reports, settings, and geofence-related views.

**How it works:**

1. A staff user opens a department or institution workflow.
2. The page presents available records and review controls.
3. Supported operations call client APIs or Spring gateway endpoints; persistence and validation differ by operation.

**Technical implementation:** Next.js routes under `WorldekovCLIENT/app/dept/` and `WorldekovCLIENT/app/institution/`; Java controllers and MongoDB repositories in `WorldekovServices/sb-gateway/`.

**User benefit:** Provides a prototype surface for reviewing submissions and managing organization-level sustainability programs.

**Implementation status:** Partially implemented; routes exist, but end-to-end workflows are not verified.

### Feature 04 â€” Forecasting and anomaly analysis

**Purpose:** Explore analytical summaries of historical activity data.

**Description:** The FastAPI service implements XGBoost-based forecast logic and anomaly analysis. Forecast and anomaly requests require at least seven historical records; the forecast implementation predicts a 30-day horizon. The anomaly endpoint uses Isolation Forest when available and includes a statistical fallback.

**How it works:**

1. A client or gateway submits a validated history payload.
2. The service builds tabular features from timestamps and activity metrics.
3. The code trains or evaluates a model for the request and returns forecast points or anomaly records.

**Technical implementation:** FastAPI endpoints in `WorldekovServices/ml-gateway/app/api/endpoints/forecast.py` and `anomaly.py`, with XGBoost, pandas, NumPy, and scikit-learn-related code.

**User benefit:** Demonstrates possible analytical workflows over submitted activity histories.

**Implementation status:** Algorithm code is present; accuracy, runtime dependencies, and production suitability are not validated. The model outputs are experimental and should not be treated as verified predictions.

### Feature 05 â€” Optimization suggestions

**Purpose:** Rank candidate sustainability actions using configured carbon, cost, and ease weights.

**Description:** The FastAPI optimization endpoint uses OR-Tools with a SCIP solver to choose a bounded number of candidate actions for household or institution requests.

**How it works:**

1. The caller submits candidate actions, weights, and action limits.
2. The service creates binary decision variables and a weighted objective.
3. The solver returns selected actions when a feasible solution is found.

**Technical implementation:** `WorldekovServices/ml-gateway/app/api/endpoints/optimization.py`, OR-Tools, and Pydantic request/response models.

**User benefit:** Shows how candidate actions could be ordered against explicit objective weights.

**Implementation status:** Implemented endpoint logic; objective assumptions and results have not been independently validated for real operational decisions.

### Feature 06 â€” OCR and AI-assisted classification

**Purpose:** Demonstrate document text extraction and sustainability-action classification.

**Description:** The client has an OCR route that attempts configured Gemini vision and FastAPI OCR, and a classification route that can call Gemini or Groq before using a deterministic local classifier. The ML service OCR endpoint uses Tesseract through `pytesseract`.

**How it works:**

1. The client submits an image or action description.
2. A route handler tries the configured provider or local/service-side processing path.
3. The handler returns extracted or classified content when available.

**Technical implementation:** Next.js route handlers under `WorldekovCLIENT/app/api/ocr/` and `app/api/ai/`; FastAPI OCR endpoint and `pytesseract`.

**User benefit:** Reduces manual entry in the prototype workflow and illustrates an AI-assisted review path.

**Implementation status:** Partially implemented. OCR has a synthetic fallback response, and provider results require human review. Tesseract and external-provider configuration are additional runtime requirements.

### Feature 07 â€” Governance, audit, and MLOps views

**Purpose:** Provide screens for governance records, audit review, and ML-operations concepts.

**Description:** The client and gateway include audit pages, model cards, fairness-report views, model registry pages, alerts, experiments, canary and pipeline screens, and administrative controls. Some MLOps/LLM configuration endpoints use in-memory state or placeholder logic.

**How it works:**

1. A user opens an audit, administration, or MLOps page.
2. The screen requests a related endpoint or displays configured/example data.
3. Implemented controller operations read or update available records.

**Technical implementation:** Next.js route groups, Spring Boot admin/audit/MLOps controllers, and FastAPI audit/MLOps endpoints.

**User benefit:** Makes governance and operational concepts inspectable in the prototype.

**Implementation status:** Partially implemented; the presence of a governance screen is not proof of an immutable ledger, a validated fairness assessment, or a full model registry.

### Feature 08 â€” Desktop and Android shells

**Purpose:** Provide native-window or mobile-container entry points for the web experience.

**Description:** Electron creates a desktop window and exposes a limited set of native window, notification, and system-metric operations. Capacitor configuration and Android Gradle files are present.

**How it works:**

1. Electron loads the configured `ELECTRON_START_URL` or `APP_URL` (defaulting to the local Next.js address).
2. The Capacitor shell is configured with a web directory and server URL.
3. The corresponding npm scripts invoke Electron Builder or Capacitor/Gradle commands.

**Technical implementation:** `WorldekovCLIENT/electron/`, `capacitor.config.ts`, and the Android project.

**User benefit:** Provides a path to try the client in desktop and Android containers.

**Implementation status:** Configuration is present; packaged builds, signing, offline operation, and device behavior are not verified.

### Feature inventory

| Feature | Module | Status | Verification evidence |
|---|---|---|---|
| Persona dashboards | Next.js client | UI present; integration varies | App Router pages under `WorldekovCLIENT/app/` |
| Household/student workflows | Client and Spring gateway | Partial | User/student pages and Java controllers/repositories |
| Forecast and anomaly endpoints | FastAPI ML gateway | Code present; unvalidated | `forecast.py`, `anomaly.py` |
| Optimization | FastAPI ML gateway | Code present; unvalidated | OR-Tools endpoint in `optimization.py` |
| OCR and SDG classification | Next.js routes and FastAPI | Partial; fallback behavior exists | OCR and classifier route handlers |
| Governance and MLOps | Client, Spring, FastAPI | Partial; placeholder endpoints exist | Audit/admin/MLOps route and controller groups |
| Desktop/mobile wrappers | Electron and Capacitor | Configured; builds unverified | Electron source, Capacitor config, Android project |

### Supporting capabilities

- OpenAPI/Swagger dependency and API-oriented endpoint organization in the Spring service.
- MongoDB access through the MongoDB Node.js driver and Spring Data MongoDB.
- Server-sent notification endpoint code in the Spring service and client.
- Contrast-audit and seed scripts in the Next.js client.
- Repository-provided screen and research-result figures under `figures/`.

---

## 6. How It Works

### System execution overview

The web client runs as a Next.js application. Its route handlers can access server-side environment configuration and MongoDB, and the browser-side API client can call the Spring gateway. The Spring service uses Spring MVC, Spring Security/JWT-related code, and Spring Data MongoDB; its proxy service forwards selected requests to the FastAPI gateway with an internal service header. FastAPI exposes health and analytical routes.

The repository also contains external-service integrations and client wrappers. Their availability depends on credentials, service URLs, and runtime configuration. The wrappers load a web URL; the repository does not demonstrate a fully bundled local backend stack.

### Primary execution lifecycle

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#C0C0C0', 'primaryTextColor': '#414A4C', 'primaryBorderColor': '#C9A227', 'lineColor': '#C9A227', 'secondaryColor': '#D4AF77', 'tertiaryColor': '#F8F6F0', 'background': '#F8F6F0'}}}%%
flowchart TD
    A["Start Next.js client"] --> B["Load environment configuration"]
    B --> C["Render public page or role-oriented route"]
    C --> D["User action or page data request"]
    D --> E{"Request destination"}
    E -->|"Next.js route"| F["Validate and process in route handler"]
    E -->|"Gateway API"| G["Spring Boot REST controller"]
    G --> H["MongoDB repository or ML proxy"]
    H -->|"ML request"| I["FastAPI endpoint"]
    F --> J["JSON response or route-specific fallback"]
    H --> J
    I --> J
    J --> K["Update client view"]
```

*This flow summarizes code paths; actual routes differ, and not every client operation reaches a persistent backend.*

### Request processing

1. **Input:** Browser interactions, JSON API payloads, and uploaded image data.
2. **Validation:** Next.js handlers perform route-specific checks; the Spring service uses Spring Validation dependencies and request models; FastAPI uses Pydantic models for typed endpoint payloads.
3. **Processing:** Client handlers, Java domain services/controllers, or Python endpoint functions process requests.
4. **Persistence:** MongoDB is used by the client and Spring gateway where configured. Some other state is local, in-memory, seeded, or simulated.
5. **Response:** Typically JSON over HTTP; the notification endpoint also exposes a server-sent event stream.
6. **Error handling:** Route-specific HTTP errors, Spring responses, and FastAPI HTTP errors are present. Some client/service paths also catch provider failures and return a fallback; inspect the specific route before relying on its response.

### Component interaction

- The browser renders the Next.js UI and may call Next.js route handlers or the configured Spring gateway.
- Next.js server routes can connect to MongoDB and configured external APIs.
- Spring Boot controllers expose `/api/v1/...` routes and use MongoDB repositories.
- Spring's proxy service can forward ML requests to the FastAPI service.
- FastAPI exposes its own API under `/api/v1`; the health route is available at `/health`.
- Electron and Capacitor are configured as shells around a web URL rather than independent local service implementations.

### Data lifecycle

Data may originate from a user form, a seeded record, an external API, or a generated example. Depending on the route, it may be validated and written to MongoDB, held in memory, processed for a response, or represented only in client state. The repository does not define a single canonical schema or a consistent retention/deletion policy across all data paths.

The client database seed endpoint is destructive by default: its reset behavior deletes existing documents in each targeted collection before inserting sample data. Do not run it against a database containing data you need to preserve.

### Failure handling

MongoDB connectivity helpers can report no configured/available database, gateway clients use request timeouts, and several routes catch external-provider errors. Some features continue with local fallback or synthetic output rather than failing closed. Therefore a successful-looking response does not always mean that an external model, real meter, or persistent database produced it. Confirm the response's source and status before using results.

---

## 7. Technology Stack

### Technology overview

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Primary language | TypeScript | 5.7.x range | Web application and client API code |
| Frontend | Next.js / React | Next.js 15.x; React 19.x | App Router pages, route handlers, and UI |
| Styling and UI | Tailwind CSS | 4.x | Utility styling and responsive layouts |
| Backend gateway | Java / Spring Boot | Java 17; Spring Boot 4.0.7 | REST API, security configuration, and persistence |
| ML service | Python / FastAPI | Python 3.11; FastAPI `>=0.100` | Analytical, OCR, and model-oriented endpoints |
| Database | MongoDB | Driver 7.5.x; server version not pinned | Application persistence where configured |
| Authentication | Custom session/JWT-related code | Project implementation | Session display and API token handling; not production-ready |
| API description | Springdoc OpenAPI | 2.6.0 | Spring API documentation UI |
| Testing dependencies | pytest, Spring Boot Test | pytest `>=7`; Maven-managed | Test tooling dependencies; no test files found in current tree |
| Desktop wrapper | Electron | 44.5.x | Desktop window and native IPC |
| Android wrapper | Capacitor | 8.5.x | Android web-container integration |

Versions above come from the manifests; ranges are not a guarantee of the exact installed versions. The repository also includes Recharts, Three.js, Motion, Lucide, XGBoost, scikit-learn, OR-Tools, and Tesseract-related packages.

### Programming languages

- **TypeScript and JavaScript:** Next.js pages, route handlers, shared components, Electron code, and project scripts.
- **Java:** Spring Boot gateway controllers, services, configuration, and MongoDB entities/repositories.
- **Python:** FastAPI service, request models, and analytical/processing endpoints.
- **CSS:** Application styling and design-system styles.
- **Gradle and Maven configuration:** Android build configuration and Java service build.

### Frontend technologies

The active client uses Next.js App Router, React, TypeScript, Tailwind CSS, and ESLint. Client route groups are organized by persona and domain. The UI also uses dependencies for charting, icons, animation, 3D rendering, and document export.

`WorldekovReactClient/`, a separate Vite client referenced by the Pages workflow and some documentation, is absent from the current worktree. The Next.js app under `WorldekovCLIENT/` is the available client source.

### Backend technologies

The Spring Boot service uses Spring Web, Spring Security, Bean Validation, Actuator, Spring Data MongoDB, Springdoc OpenAPI, and JWT libraries. The FastAPI service uses Pydantic settings/models and libraries for XGBoost, scikit-learn, OR-Tools, HTTP, image processing, multipart requests, and OCR.

### Database and storage

MongoDB is used through the Node.js MongoDB driver in Next.js server-side code and Spring Data MongoDB in Java. No central schema migration system was found. The domain model is represented by Java classes and collections, with some collection documents also created by the client seed route.

The project also uses in-memory Python structures for selected LLM configuration/telemetry and simulated substation data. These are not durable storage.

### External integrations

| Integration | Purpose | Connection method | Status |
|---|---|---|---|
| MongoDB | Store application and domain records | MongoDB driver / Spring Data repositories | Implemented where configured; credentials and data model need operator configuration |
| Gemini | OCR and AI-assisted classification/assistant workflows | Google GenAI SDK or HTTP-backed service code | Optional provider integration; credentials and successful runtime calls are unverified |
| Groq | AI-assisted classification and related client paths | Groq SDK | Optional provider integration; credentials and successful runtime calls are unverified |
| Brevo | Send verification messages | HTTPS API from a Next.js route | Code present; requires valid account configuration |
| OpenWeather | Climate/weather view | HTTPS API from a Next.js route | Code present; requires a valid key and reachable provider |
| FastAPI ML gateway | Forecast, anomaly, optimization, and OCR services | HTTP; direct or via Spring proxy | Service code present; deployment and end-to-end connectivity are unverified |

### Development and build tools

- npm and the checked-in `WorldekovCLIENT/package-lock.json` for the web client.
- Maven Wrapper and `pom.xml` for the Spring service.
- `uv.lock`, `pyproject.toml`, and `requirements.txt` for the Python service.
- ESLint and a custom contrast-audit script for the Next.js client.
- Gradle Wrapper for the Android project.
- Electron Builder for desktop packaging.

---

## 8. Application Preview

### Interface overview

The available client is a dashboard-led Next.js application. Its routes are grouped into household/user, student, department, institution, region, audit, MLOps, admin, and shared utility areas. The visual assets in `figures/` illustrate representative screens, but are not necessarily captures from the current runtime.

### Login and role selection

![Login page concept](figures/B.1%20Login%20Page.png)

**Purpose:** Illustrate the login and role-selection experience.

**Main elements:**
- Email and password form fields.
- Role/domain-related UI and sample persona entry points.
- Database and authentication status indicators.

**User interaction:** The login UI routes a session to a role-oriented dashboard. Current authentication code has development/demo behavior and does not securely verify the submitted password; do not use it to authenticate real users.

### Institution and department workflows

![Department verification queue concept](figures/B.4%20Department%20Verification%20Queue.png)

**Purpose:** Illustrate a staff review queue for submitted activity.

**Main elements:**
- Queue-oriented record presentation.
- Review actions and contextual evidence fields.
- Institution and department navigation.

**User interaction:** Related client routes and Spring API endpoints exist; persistence and authorization must be verified for each operation.

### Auditor and MLOps views

![Auditor ledger concept](figures/B.5%20Auditor%20Redacted%20Ledger.png)

**Purpose:** Illustrate an auditor-facing view of records and model-related information.

**Main elements:**
- Audit and tenant-history pages.
- Model-card and fairness-report routes.
- Export and review controls.

**User interaction:** Pages may request backend data or display example values. The image does not establish that records are immutable or that a fairness report is independently validated.

### Responsive behavior

The client uses responsive CSS utility classes. Electron has a minimum configured desktop window size, and an Android Capacitor project is included. No responsive test matrix or device-specific verification is included. The Android configuration points to a web URL, so offline functionality is not established.

### Non-visual project preview

The backend exposes health and domain APIs. The FastAPI application defines `GET /health`; its other routes are included under `/api/v1`. The Spring service organizes REST routes under `/api/v1/...` and includes an OpenAPI UI dependency. Exact availability depends on service configuration and successful startup.

---

## 9. Getting Started

### Prerequisites

| Requirement | Minimum version | Purpose |
|---|---|---|
| Node.js | 20 LTS recommended | Next.js client and Electron tooling |
| npm | Version bundled with Node.js | Install client dependencies |
| Java JDK | 17 | Spring Boot gateway |
| Python | 3.11 | ML gateway; required by `pyproject.toml` |
| MongoDB | Reachable compatible server/cluster | Persistent data for configured paths |
| Tesseract OCR | Installed executable | Required by the FastAPI `pytesseract` OCR path |
| Android SDK | As required by the Android Gradle build | Optional Android packaging |

External-provider keys are only required for the integrations that use them. A local MongoDB instance or configured MongoDB cluster is needed for persistent database workflows.

### Clone the repository

```bash
git clone https://github.com/TheOrionGD/Worldekov.git
cd Worldekov
```

### Install dependencies

Install the web client dependencies:

```bash
cd WorldekovCLIENT
npm ci
```

The Spring service uses its Maven Wrapper, and the ML service has both a `uv.lock` and a `requirements.txt`. See the service-specific commands below.

### Environment configuration

There is a repository-level `.env.example` and separate examples under `WorldekovServices/ml-gateway/` and `WorldekovServices/sb-gateway/`. Create local environment files in the working directory expected by each framework, then provide real values through your local secret-management process. Do not commit populated environment files.

For the Next.js app, create `WorldekovCLIENT/.env.local` and set only the variables required by the features you intend to run. The root example lists names such as:

```env
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB_NAME=worldekov
NEXT_PUBLIC_GATEWAY_URL=http://localhost:8080
ML_SERVICE_URL=http://localhost:8000
GEMINI_API_KEY=replace_with_your_own_key
GROQ_API_KEY=replace_with_your_own_key
BREVO_API_KEY=replace_with_your_own_key
OPENWEATHER_API_KEY=replace_with_your_own_key
```

| Variable | Required / optional | Purpose |
|---|---|---|
| `MONGODB_URI` | Required for MongoDB-backed Next.js routes | MongoDB connection string |
| `MONGODB_DB_NAME` | Optional; client code defaults to `worldekov` | Client database name |
| `SPRING_DATA_MONGODB_URI` | Required for Spring persistence | Spring Data MongoDB connection URI |
| `NEXT_PUBLIC_GATEWAY_URL` | Required for client-to-Spring calls; code has a hosted fallback | Spring gateway base URL |
| `ML_SERVICE_URL`, `WORLDEKOV_ML_SERVICE_URL` | Required when the respective client/Spring paths call FastAPI; code also has fallbacks | FastAPI base URL |
| `INTERNAL_SERVICE_KEY`, `WORLDEKOV_INTERNAL_SERVICE_KEY` | Required and matching for protected Spring-to-FastAPI calls | Internal service authentication |
| `JWT_SECRET`, `WORLDEKOV_JWT_SECRET` | Set before using the respective JWT flows | JWT signing configuration; no usable secret is supplied here |
| `JWT_EXPIRATION_MS`, `WORLDEKOV_JWT_EXPIRATION_MS` | Optional; code provides defaults | Token lifetime in milliseconds |
| `GEMINI_API_KEY`, `GROQ_API_KEY` | Optional; needed only by corresponding provider call paths | External LLM/OCR provider access |
| `LLM_API_KEY` | Optional; LLM gateway implementation is incomplete | Generic/fallback provider key |
| `BREVO_API_KEY` | Needed for Brevo mail delivery | Transactional email provider credential |
| `BREVO_SENDER_EMAIL` | Optional; code has a fallback sender | Sender address for email |
| `OPENWEATHER_API_KEY`, `NEXT_PUBLIC_OPENWEATHER_API_KEY` | Optional configuration for the weather route | OpenWeather access; source also contains a fallback, which should not be relied on |
| `APP_URL` | Optional | Application URL used by service configuration/wrapper fallback |
| `ELECTRON_START_URL` | Optional; wrapper has a local fallback | Web URL loaded by Electron |
| `CAPACITOR_SERVER_URL` | Optional; wrapper has a local fallback | Web URL loaded by Capacitor |
| `GATEWAY_URL` | Optional; configuration has a default and usage is not fully verified | FastAPI-side gateway URL |
| `MINIO_URL` | Required when using MinIO | Object-storage endpoint |
| `MINIO_ACCESS_KEY`, `MINIO_SECRET_KEY` | Required when using authenticated MinIO operations | Object-storage credentials |
| `NODE_ENV` | Runtime-managed in normal Next.js use | Node/Next.js environment mode |
| `DISABLE_HMR` | Optional development flag | Disables hot-module reload when set as supported by client config |
| `TAURI_EXPORT` | Optional build flag | Enables unoptimized export behavior in Next.js config |

The service examples and Spring property names are not perfectly uniform. In particular, verify the environment variable-to-property mapping used by the Spring service for MongoDB, JWT, and ML proxy configuration. Do not rely on any development fallback credentials or secrets present in source or example files.

### Database setup

Configure a MongoDB URI for the Next.js and Spring services. The repository does not provide a database migration workflow. The client has database status and initialization/seed routes, but seeding is destructive by default and writes example data. Use a disposable development database if testing those routes.

No database command can be prescribed universally because the repository does not pin a MongoDB server version or deployment target.

### Start the development environment

Run each component in a separate terminal.

Start the web client:

```bash
cd WorldekovCLIENT
npm run dev
```

Start the Spring gateway:

```bash
cd WorldekovServices/sb-gateway
./mvnw spring-boot:run
```

On Windows PowerShell, use `.\mvnw.cmd spring-boot:run`.

Start the ML gateway with Python 3.11:

```bash
cd WorldekovServices/ml-gateway
python -m venv .venv
```

Activate the virtual environment, then install dependencies and start FastAPI:

```bash
python -m pip install -r requirements.txt
python -m pip install pandas numpy
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The service source imports pandas and NumPy, but neither is listed directly in the current `pyproject.toml` or `requirements.txt`; the extra installation command accounts for that manifest gap. Review and reconcile the dependency manifests before preparing a reproducible deployment.

The web client defaults to port `3000`, the Spring gateway is configured for port `8080` in the project examples, and the ML service example uses port `8000`. Configure all base URLs consistently.

### Build the application

Build the Next.js client:

```bash
cd WorldekovCLIENT
npm run build
```

Build the Spring gateway:

```bash
cd WorldekovServices/sb-gateway
./mvnw package
```

Build the Android debug package from the client directory (requires Android tooling):

```bash
cd WorldekovCLIENT
npm run android:build
```

Electron packaging is configured through `npm run electron:build`; it may require signing assets and credentials that are not suitable for committing. The build has not been verified as part of this documentation update.

### Run tests

No frontend test script or frontend test files, Java test source files, or Python test files were found in the current tree. The repository does include test dependencies. Do not interpret that as evidence of test coverage.

Available checks include:

```bash
cd WorldekovCLIENT
npm run lint
```

The Spring Maven test lifecycle can be invoked with `./mvnw test`, but no project test classes were found. There is no verified automated test command for the ML service in the current repository.

### Verify installation

- Open the Next.js development URL shown by `npm run dev` (normally `http://localhost:3000`).
- FastAPI exposes `GET http://127.0.0.1:8000/health` and returns a service health JSON response when running.
- Check the Spring gateway's Actuator or OpenAPI endpoints only after configuring the service and confirming which endpoints are exposed.
- Confirm MongoDB reachability separately; a running frontend does not imply database connectivity.

### Troubleshooting

| Problem | Possible cause | Resolution |
|---|---|---|
| Next.js API calls cannot reach the gateway | Incorrect `NEXT_PUBLIC_GATEWAY_URL` or gateway is not running | Verify the URL and start the Spring service |
| FastAPI returns an import error for pandas or NumPy | Direct Python imports are missing from declared dependencies | Install them in the active environment and update dependency manifests before deployment |
| ML requests return forbidden | The internal service key is missing or does not match between services | Configure matching local secrets and verify gateway property mapping |
| OCR returns an error or no useful text | Missing Tesseract binary, unsupported image, or provider not configured | Install/configure Tesseract or set up an approved external provider; review returned method/status |
| Database views show no persistent records | MongoDB is not configured/reachable or the relevant route uses sample/local state | Check the database status route and the feature's actual data source |
| Android build fails | Android SDK/Gradle prerequisites or server URL are missing | Install Android tooling, sync Capacitor, and verify `CAPACITOR_SERVER_URL` |

---

## 10. How to Use

### Initial access

Start the Next.js app using the development command above and visit its local URL. The root route checks client session state and directs users to a public landing page or a role dashboard. To use backend-backed screens, start and configure the relevant gateway services as well.

### Authentication workflow

The login screen offers sign-in, registration, role selection, and sample persona entry points. The code stores session information in browser storage and a `worldekov_session` cookie. The current client sign-in method does not validate the supplied password, and local fallback behavior can create a session when a request fails. The Java service's login implementation also creates or retrieves a user without verifying a password. OTP-related code is present, but the service implementation and delivery configuration need review.

This workflow is appropriate only for local prototype exploration. Do not enter real credentials or use it to protect sensitive data.

### Main application workflow

1. Open the public landing or login page.
2. Select or enter a sample persona for navigation testing.
3. Review the persona's dashboard and related pages.
4. For a workflow that calls a service, start the relevant backend and configure its URL and dependencies.
5. Treat displayed metrics and results as illustrative unless their data source and validation have been independently confirmed.

### Household and student dashboards

**Purpose:** Explore individual and student sustainability pages.

**Instructions:**

1. Navigate to `/user/dashboard` or `/student/dashboard`.
2. Use the relevant navigation to open activity, goals, devices, challenges, history, or digital-twin pages.
3. Submit sample activity only in a local or disposable environment.
4. Check whether the particular page uses API-backed data or local/example state.

**Expected output:** Persona-oriented dashboard and workflow screens.

**Error handling:** API and database errors vary by page; some pages may show local fallback or seeded information.

### Department and institution review

**Purpose:** Explore organizational verification and administration pages.

**Instructions:**

1. Open `/dept/dashboard` or `/institution/dashboard`.
2. Navigate to verification, onboarding, challenge, or reporting pages.
3. Inspect sample records and available controls.
4. Do not submit real organizational data unless authentication, authorization, persistence, and privacy have been reviewed.

**Expected output:** Review-oriented interfaces and, where implemented, API responses from the Spring gateway.

**Error handling:** Availability depends on Spring configuration, MongoDB connectivity, and the particular controller implementation.

### Role-based operations

| Role | Intended actions | Restrictions and caveats |
|---|---|---|
| `user` | Household activity, goals, devices, reports | Server-side role enforcement is not established as production-safe |
| `student` | Challenges, project and proof workflows, student activity | Verification and record integrity require review |
| `dept` | Review student submissions and department workflows | Endpoint permissions and tenant boundaries require review |
| `institution` | Institution-level reports, departments, and program settings | Persistence and authorization vary by operation |
| `region` | Regional dashboards, institutions, benchmarks, and support workflows | Aggregation data may be seeded or incomplete |
| `audit` | Inspect audit and compliance-oriented views | Do not assume the ledger is immutable or independently certified |
| `mlops` | Inspect models, pipeline, and configuration screens | Several model/LLM configuration routes are incomplete or in-memory |
| `admin` | Inspect administrative controls and platform views | Do not expose to untrusted users; production authorization is not verified |

### Common usage scenarios

**Scenario 1 â€” Explore a household dashboard**

Start the client, open the household dashboard, and review the available goals, devices, history, and reports. The shown values may be sample data; verify the backing endpoint before treating them as actual consumption.

**Scenario 2 â€” Inspect a student proof-review flow**

Open the student challenge pages and the department verification queue. The UI illustrates submission and review concepts. Use only disposable test records unless the selected API and database are configured and secured.

### Ending a session

Use the application's logout action to clear its browser-side token, user record, and session cookie. Stop development processes with the normal terminal interrupt. Logout does not revoke a server-side token or invalidate any external provider session unless a separately implemented service does so.

---

## 11. Project Highlights

### Engineering highlights

- **Separated service roles:** The web client, Spring API gateway, and Python ML gateway have distinct source trees and build manifests.
- **Role-oriented routing:** The client organizes a broad set of workflows by persona and administrative domain.
- **Analytical prototypes:** Forecast, anomaly, optimization, and OCR code is separated into FastAPI endpoint modules.
- **Multiple delivery shells:** Electron and Capacitor/Android project configuration is included alongside the web app.

### Important implementation decisions

| Decision | Reason | Technical impact |
|---|---|---|
| Separate API and ML services | Keep domain APIs and analytical code in separate components | Spring can proxy selected requests to FastAPI; both services need coordinated configuration |
| MongoDB persistence | Use a document database for application records | Domain classes and collections exist, but no central migration/schema workflow was found |
| Persona-specific page groups | Match interface navigation to user responsibilities | Many routes and role assumptions must remain consistent across client and server |
| Web wrappers for desktop/mobile | Reuse the web experience in Electron and Capacitor | Shells depend on a reachable web URL and do not establish offline capability |

### Distinctive capabilities

The code combines a wide set of sustainability-oriented persona screens with examples of analytical processing and governance UI. The clearest technical separation is between the Next.js client, the Spring Boot domain gateway, and the FastAPI analytical service. The most important qualification is that the codebase mixes live integration paths with mocks, seeds, and fallback responses.

### Engineering challenges

The implementation must coordinate role names and routes across the client and APIs; configure several languages and service runtimes; manage database and external-service settings; and distinguish example data from verified operational signals. Repository evidence also shows inconsistent environment variable naming and a Python dependency manifest gap that affect repeatable local setup.

### Implementation status summary

| Area | Status | Notes |
|---|---|---|
| Next.js client | Source present | Build and runtime have not been verified for this README update |
| Spring Boot gateway | Source and Dockerfile present | MongoDB/JWT/proxy configuration needs careful local setup |
| FastAPI ML gateway | Source and dependency manifests present | Some endpoint logic is present; model quality and service dependencies are not validated |
| MongoDB integration | Implemented in parts | No central migrations; seed route can delete data |
| Authentication and authorization | Prototype/incomplete | Password verification is absent from current login path; do not use for real accounts |
| CI/CD | Partial/stale configuration | Pages workflow targets a Vite client directory absent from the current worktree |
| Automated tests | Not evidenced | Test dependencies exist, but no test files were found in the current source tree |

---

## 12. Technical Overview

### Project structure

```text
Worldekov/
â”œâ”€â”€ .github/
â”‚   â””â”€â”€ workflows/
â”‚       â””â”€â”€ deploy-pages.yml
â”œâ”€â”€ figures/                          # Checked-in interface and research figures
â”œâ”€â”€ script/
â”‚   â””â”€â”€ scan_seed_mock_data.js
â”œâ”€â”€ WorldekovCLIENT/
â”‚   â”œâ”€â”€ app/                          # Next.js pages and route handlers
â”‚   â”œâ”€â”€ components/                   # Shared and domain UI
â”‚   â”œâ”€â”€ context/                      # Client contexts
â”‚   â”œâ”€â”€ electron/                     # Electron main/preload code
â”‚   â”œâ”€â”€ hooks/
â”‚   â”œâ”€â”€ lib/                          # API, auth, data, and service helpers
â”‚   â”œâ”€â”€ scripts/
â”‚   â”œâ”€â”€ android/                      # Capacitor Android project
â”‚   â”œâ”€â”€ package.json
â”‚   â””â”€â”€ capacitor.config.ts
â”œâ”€â”€ WorldekovServices/
â”‚   â”œâ”€â”€ ml-gateway/
â”‚   â”‚   â”œâ”€â”€ app/api/endpoints/
â”‚   â”‚   â”œâ”€â”€ app/core/
â”‚   â”‚   â”œâ”€â”€ pyproject.toml
â”‚   â”‚   â”œâ”€â”€ requirements.txt
â”‚   â”‚   â””â”€â”€ uv.lock
â”‚   â””â”€â”€ sb-gateway/
â”‚       â”œâ”€â”€ src/main/java/com/worldekov/gateway/
â”‚       â”œâ”€â”€ Dockerfile
â”‚       â””â”€â”€ pom.xml
â”œâ”€â”€ .env.example
â”œâ”€â”€ LICENSE
â””â”€â”€ README.md
```

`WorldekovReactClient/` is not present in the current worktree, despite being referenced by the GitHub Pages workflow and some repository documentation.

### Module responsibilities

| Module | Responsibility | Main implementation |
|---|---|---|
| Next.js client | UI, page routing, some server-side APIs and Mongo access | `WorldekovCLIENT/app/`, `lib/`, `components/` |
| Spring gateway | Domain REST APIs, persistence repositories, auth/security configuration, ML proxy | `WorldekovServices/sb-gateway/src/main/java/com/worldekov/gateway/` |
| FastAPI ML gateway | Analytical and OCR endpoints | `WorldekovServices/ml-gateway/app/` |
| Electron wrapper | Desktop window, IPC, notifications, and system metrics | `WorldekovCLIENT/electron/` |
| Capacitor Android wrapper | Android packaging and web URL configuration | `WorldekovCLIENT/android/`, `capacitor.config.ts` |
| Figures | Illustrative interface and research-result images | `figures/` |

### Internal architecture

The client contains UI route groups, contexts, shared component libraries, and Next.js API handlers. The Java gateway uses Spring controllers, services, repositories, configuration, and domain packages. The Python service uses FastAPI routers, Pydantic schemas/settings, and endpoint modules. HTTP requests connect the services; MongoDB is the shared persistence technology where implemented.

No single root orchestrator or complete local deployment definition was found. Start and configure each service separately.

### Data flow

Browser interaction is handled by a React page or client component. Depending on the operation, data may be sent to a Next.js route handler or to the Spring API client. A Spring controller may use a MongoDB repository or forward an ML request to FastAPI. The response is returned as JSON and rendered by the client. Some routes bypass persistence or use in-memory/synthetic data.

### API interaction

The frontend API client uses `NEXT_PUBLIC_GATEWAY_URL` or a code-defined fallback. Its requests attach a browser-stored bearer token when present and use a request timeout. The Spring gateway groups APIs under `/api/v1`. FastAPI includes its router under `/api/v1`, with health at `/health`; most analytical routes require the configured internal-service header.

### Database interaction

Next.js uses the MongoDB Node.js driver. Spring uses Spring Data MongoDB entities and repositories. Collection names and document structures are represented across service code and the seed route; a single schema definition or migration tool was not found. Some ML service state is held in Python memory and is lost when the process restarts.

### State and processing

Client auth and some UI state use React context and browser storage. The Spring service uses stateless security configuration and JWT-related filters. FastAPI processes request payloads in endpoint functions; forecast logic fits a model per request rather than demonstrating a managed model-serving registry. Notification streaming is implemented as an SSE endpoint in the Java gateway and an EventSource client helper.

### Configuration management

Configuration comes from Next.js environment variables, Python `pydantic-settings`, Spring properties/environment values, and Capacitor/Electron runtime settings. The examples contain overlapping names, and the Spring service uses property names that may need explicit environment mapping. Configure each service independently and do not assume that a root `.env` file is loaded by all runtimes.

### Important implementation constraints

- The client seed endpoint resets collections by default and is destructive.
- Several routes and service modules use example, simulated, or in-memory data.
- Python source imports pandas and NumPy although the current Python dependency files do not declare them directly.
- The Spring gateway's JWT, MongoDB, and internal-service configuration must be supplied safely; do not rely on source defaults.
- The GitHub Pages workflow references the missing `WorldekovReactClient/` directory, not the available Next.js client.
- Native packaging, model performance, data correctness, and production behavior are not verified.

---

## 13. Security and Reliability

### Authentication

The repository has login/register/OTP routes, session-cookie and browser-storage handling, JWT-related Java classes, and a Spring JWT filter. However, the current client sign-in implementation ignores the supplied password and creates a session through the local login route. The Java login path also creates or retrieves users without password verification. OTP handling and message delivery should not be assumed secure or production-ready without additional review.

Do not use the current authentication path for real accounts, passwords, or sensitive deployments.

### Authorization

Role values and persona-specific route groups are defined in the client. Spring Security requires authentication for most API paths, but role-specific server-side authorization must be verified endpoint by endpoint. Client route protection and role selection are not substitutes for server-side authorization. Multi-tenant isolation is not independently verified.

### Input validation

Request validation exists in parts of the Java and Python services, and Next.js handlers perform route-specific checks. Validation coverage is not uniform across all handlers. Treat uploaded files, model inputs, email fields, and externally supplied text as untrusted.

### Secret management

Environment examples document several integration settings, but source files also contain development fallback configuration. Do not publish actual API keys, database URIs, signing keys, service credentials, or signing certificates. Replace insecure defaults and rotate any credentials that may have been used outside a local prototype.

### Data protection

MongoDB connectivity and some audit-oriented entities are present. The repository does not establish complete encryption-at-rest/in-transit policy, a verified immutable audit chain, data-retention controls, or production-ready tenant isolation. Avoid real personal or institutional data until these properties have been reviewed and tested.

### Error handling

The services use HTTP errors, logging, and route-specific fallback behavior. Some fallbacks return synthetic data or success-shaped responses; clients should inspect status and source metadata rather than treating every successful HTTP response as verified data. Reliability behavior varies by endpoint.

### Dependency security

The repository includes lockfiles for the Next.js client and Python service, and a Maven dependency manifest for Spring. No automated dependency vulnerability workflow was found in the current GitHub Actions configuration. Review and update dependency versions using the appropriate package tooling before deployment.

### Reliability considerations

The client API helper includes request timeouts. Spring includes Actuator dependencies and a Dockerfile. The FastAPI service exposes a health route. These mechanisms do not establish production monitoring, retry policy, graceful cross-service recovery, backup, or restore procedures.

### Known limitations

- Authentication and authorization are not suitable for production use as currently implemented.
- Environment examples and source defaults require security review; do not reuse development secrets.
- Service fallbacks and simulated values can be mistaken for real data.
- The notification, LLM, and model-operation surfaces are not uniformly backed by durable state.
- No complete automated security or integration test suite was found.

---

## 14. Testing and Deployment

### Testing strategy

The repository includes test tooling dependencies but no test files were found for the current client, Spring service, or FastAPI service. The available contrast-audit script is a project-specific UI check; it is not a replacement for unit, integration, or security tests.

### Test inventory

| Test area | Framework or method | Coverage | Verification status |
|---|---|---|---|
| Next.js client | ESLint script; no test runner script found | Static linting only | Not run for this README change |
| Spring gateway | Spring Boot Test and Testcontainers dependencies | No test source files found | Not evidenced |
| FastAPI gateway | pytest dependency | No Python test files found | Not evidenced |
| UI contrast | `npm run audit:contrast` | Custom contrast audit script | Available; not run for this README change |

### Execute tests

The following commands are available, but a successful run is not claimed here:

```bash
cd WorldekovCLIENT
npm run lint
npm run audit:contrast
```

```bash
cd WorldekovServices/sb-gateway
./mvnw test
```

### Build verification

```bash
cd WorldekovCLIENT
npm run build
```

```bash
cd WorldekovServices/sb-gateway
./mvnw package
```

No full build or service integration run is claimed as part of this documentation update.

### CI/CD

The repository has a GitHub Pages workflow triggered by changes to `WorldekovReactClient/` and a branch named `theoriongd`. It installs and builds that Vite app, then deploys it to GitHub Pages. The `WorldekovReactClient/` directory is absent from the current worktree, so this workflow does not currently target the active Next.js app and is likely to fail until the path/configuration is reconciled.

No automated build/deploy workflow for the active Next.js client or FastAPI service was found.

### Deployment architecture

The Spring gateway includes a multi-stage Dockerfile exposing port 8080. The Python ML gateway has no Dockerfile in the current tree. The Next.js client uses standalone output configuration and has Electron/Capacitor packaging commands. Render service URLs appear as defaults in code, but their current availability and deployment configuration have not been verified.

### Deployment procedure

1. Resolve the authentication, secret-management, and authorization limitations before exposing services.
2. Configure separate production environment variables for the Next.js app, Spring gateway, and FastAPI service.
3. Configure MongoDB and provider integrations with least-privilege credentials.
4. Build and test each service, then deploy to infrastructure appropriate to its runtime.
5. Verify health, API connectivity, database behavior, and fallbacks with non-sensitive test data before enabling users.

### Operational verification

FastAPI has `GET /health`. Spring includes Actuator and OpenAPI dependencies, but the deployed endpoints and access configuration should be verified. For the client, verify route behavior and its configured API destinations. Confirm that each data result comes from the intended backend rather than a local, seeded, or synthetic fallback.

### Deployment limitations

There is no verified production release procedure, container orchestration configuration, migration process, monitoring runbook, or end-to-end deployment test in the current tree. The existing Pages workflow points at a missing legacy client directory.

---

## 15. Future Improvements

### Planned technical improvements

1. **Complete authentication and authorization:** Replace demo session creation with a verified identity flow, password/OTP protections, server-side role checks, and tenant-boundary tests.
2. **Reconcile configuration and dependencies:** Normalize environment names across services, remove insecure source defaults, and declare all imported Python dependencies in a reproducible manifest.
3. **Add automated verification:** Create focused unit, integration, and end-to-end tests for core flows, persistence, error behavior, and cross-service contracts.
4. **Separate demo data from live data:** Make synthetic/fallback responses explicit, prevent success-shaped substitutes for unavailable services, and label seeded data in the UI.

### Architecture improvements

Document and standardize service contracts, environment configuration, migrations, API versioning, and local orchestration. Add a reproducible local development stack only after the actual runtime dependencies and security assumptions are settled.

### Feature improvements

Connect real data sources only with authorization, provenance, consent, and validation appropriate to the data. Add human review for OCR and AI classifications, and expose clear provenance and uncertainty for analytical outputs.

### Testing improvements

Add client component and API-handler tests, Spring controller/repository integration tests, and Python unit tests for input validation and model functions. Include service-contract tests and end-to-end workflows that verify both success and unavailable-service behavior.

### Security improvements

Replace insecure login and OTP implementations, remove hard-coded fallback credentials, enforce server-side roles and tenant scoping, tighten CORS and request controls, protect sensitive responses, and add dependency/security scanning. Review the destructive seed route and restrict it to local/test environments.

---

## 16. Skills Demonstrated

### Technical skills

| Skill | Application in this project | Evidence |
|---|---|---|
| Web application development | App Router pages, route handlers, shared UI and contexts | `WorldekovCLIENT/` |
| API/service development | Domain REST controllers and ML endpoints | `WorldekovServices/sb-gateway/` and `ml-gateway/` |
| Database integration | MongoDB driver, Spring Data repositories, seed data | Client database helpers and Java domain packages |
| Applied data processing | Forecast, anomaly, optimization, OCR, and classification code | FastAPI endpoint modules and client APIs |
| Cross-platform packaging | Electron and Capacitor configuration | `electron/`, Android project, and npm scripts |

### Engineering skills

- Organizing a multi-service repository with distinct language runtimes.
- Designing persona-oriented UI and API routes.
- Configuring database and external-service integrations.
- Building prototype workflows and visual references.
- Identifying where mock behavior, incomplete dependencies, or unverified integrations affect reliability.

### Problem-solving

The codebase explores ways to bring sustainability workflows and different user responsibilities into a common interface. It also demonstrates separate processing paths for web UI, domain APIs, and ML-oriented endpoints. Further validation is needed before these paths can support real operational decisions.

### Practical development experience

Repository evidence demonstrates implementation across a Next.js client, Java gateway, Python service, MongoDB access, and desktop/mobile wrappers. It also includes build and deployment configuration. Test coverage and production operation are not established by the current tree.

---

## 17. Author Profile

### Project author

**TheOrionGD**

The repository is published under the `TheOrionGD` GitHub account. The checked-in files do not provide a verified, detailed attribution of individual implementation responsibilities, so no additional qualifications or role claims are made here.

### Profiles

- GitHub: [https://github.com/TheOrionGD](https://github.com/TheOrionGD)
- LinkedIn: [https://www.linkedin.com/in/theoriongd/](https://www.linkedin.com/in/theoriongd/)

### Project contribution

The repository represents the Worldekov Ecosphere project and contains the client, service, configuration, and visual-reference files described in this README. Individual contributions should be confirmed from repository history or contributor records.

### Repository contributors

No complete contributor list is asserted here. Consult the repository's commit history for verified contributors.

---

## 18. License and Acknowledgements

### License

This project is distributed under the **MIT License**.

See the [LICENSE](LICENSE) file for complete licensing terms.

### Third-party acknowledgements

| Resource | Purpose | Attribution or license |
|---|---|---|
| Next.js and React | Web application framework and UI library | Refer to upstream project license notices |
| Spring Boot and Spring Data | Java API gateway and persistence | Refer to upstream project license notices |
| FastAPI and Pydantic | Python HTTP API and data validation | Refer to upstream project license notices |
| MongoDB drivers, XGBoost, scikit-learn, OR-Tools, and Tesseract bindings | Data persistence and analytical/document-processing functionality | Refer to each dependency's upstream license and notice |

### Assets and references

The repository includes interface and research-result images in `figures/`, along with visual assets under `WorldekovCLIENT/public/`. No complete third-party asset attribution register or dataset license inventory was found. Confirm the rights and attribution requirements for each asset and dataset before redistribution or production use.

### Final note

Worldekov Ecosphere is a multi-service sustainability application prototype. Its interface and selected service logic are present, but security, data provenance, integrations, model quality, tests, and production deployment require further implementation and verification.

### Related documentation

- [Product requirements](PRD.md)
- [UI/UX design](DESIGN.md)
- [Technology stack](TECH_STACK.md)
- [Development task tracking](TASK.md)
- [System architecture](ARCHITECTURE.md)
- [Database schema](DATABASE_SCHEMA.md)
- [API reference](API_DOCUMENTATION.md)
- [User flows](USER_FLOW.md)
- [Acceptance criteria](ACCEPTANCE_CRITERIA.md)
- [Environment template](.env.example)
- [Changelog](CHANGELOG.md)
- [Code of conduct](CODE_OF_CONDUCT.md)
- [Contribution guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)

---

<p align="center">
  <sub>Powered by Next.js Â· Spring Boot Â· FastAPI Â· MongoDB Â· Developed and maintained by <a href="https://github.com/TheOrionGD">TheOrionGD</a></sub>
</p>

<p align="center">
  <sub>Part of TheOrionGD Product Line Â· Worldekov Ecosphere</sub>
</p>

---

## Academic Course Context

This project was built for the following academic course/milestone:

| Field | Details |
|---|---|
| **Semester** | Foundation |
| **Course Code** | `EVS` |
| **Course Name** | Environmental Studies (EVS) Project |
| **Credits** | N/A |
| **Result / Status** | Completed |

---

## 19. Academic Course Mapping

This project was developed as part of the academic coursework undertaken during the Bachelor of Engineering in Computer Science and Engineering.

| Academic Detail | Information |
|---|---|
| Semester | SEM-7 |
| Course Code | GEA1401 |
| Course Name | Environmental Sciences |
| Project Directory | Worldekov |

### Academic Context

Worldekov applies **Environmental Sciences (`GEA1401`)** to software engineering by modeling sustainability operations and decision-support workflows across household, student, department, institution, and regional personas using a Next.js 15 client, a Java 17 Spring Boot gateway, and a Python 3.11 FastAPI ML service.

### Concepts Applied

- Multi-Scale Sustainability Modeling (household, campus, department, institution, and regional dashboards)
- Environmental Operations Analytics (FastAPI endpoints for forecasting, anomaly detection, optimization, and OCR)
- Multi-Service Decision-Support Architecture (Next.js App Router, Spring Boot REST gateway, and MongoDB persistence)
