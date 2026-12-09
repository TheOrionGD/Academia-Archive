<table align="center" width="100%">
  <tr>
    <td align="center" style="border: 2px solid #C9A227; padding: 28px; background-color: #414A4C;">
      <h1 align="center"><strong>Scholmsai</strong></h1>
      <p align="center">
        <em>An adaptive AI-powered learning management platform for students and educators</em>
      </p>
    </td>
  </tr>
</table>

---

<p align="center">
  <img src="public/LOGO%20.png" alt="Scholmsai â€” Project Logo" width="100%" />
</p>

<p align="center">
  [![License](https://img.shields.io/badge/License-MIT-C9A227?style=flat-square)](LICENSE)
  [![Status](https://img.shields.io/badge/Status-Active_Development-C0C0C0?style=flat-square)]()
  [![Technology](https://img.shields.io/badge/Built%20With-React-D4AF77?style=flat-square)]()
</p>

<p align="center">
  <strong>Role-based courses, progress tracking, adaptive AI tutoring, quizzes, and communication in a full-stack web application.</strong>
</p>

---

## 1. Project Title and Tagline

### Scholmsai

Scholmsai is a browser-based learning management system that combines course delivery, learner progress tracking, instructor tools, administration, and Google Gemini-powered learning assistance. The repository implements separate experiences for students, instructors, and administrators while sharing course, user, chat, and progress data.

The platform addresses the practical need for a self-contained academic workspace that can deliver lessons, generate course and quiz recommendations, adapt lesson content to learning preferences, track completion, and support student-instructor communication.

**Tagline:** An adaptive AI-powered learning management platform for students and educators

| Project information | Details |
|---|---|
| Project name | Scholmsai |
| Project category | Learning management system |
| Primary domain | Educational technology |
| Development status | College course-end semester project; active frontend and backend prototype |
| Primary language | TypeScript |
| Main framework | React 19 with Vite |
| Repository | [https://github.com/TheOrionGD/Scholmsai](https://github.com/TheOrionGD/Scholmsai) |
| License | MIT |

### Project identity

Scholmsai is distinguished by combining traditional LMS workflows with configurable AI assistance. Students can select learning levels, styles, tones, and pacing preferences; the application uses those preferences to generate adapted lesson content and quizzes.

The primary objective is to provide a usable role-based learning environment for academic courses while demonstrating full-stack integration between React, Express, MongoDB, browser storage, and Google GenAI.

This repository represents a web application with a React frontend and an Express/MongoDB backend. It can operate online with MongoDB or fall back to browser `localStorage` when the backend is unavailable.

### Project objectives

1. Provide role-specific dashboards for students, instructors, and administrators.
2. Support course creation, lesson delivery, enrollment, bookmarks, progress, and certificates.
3. Integrate adaptive AI features for summaries, quizzes, recommendations, support, and voice tutoring.
4. Preserve an offline-friendly fallback through browser storage while supporting MongoDB persistence.

---

## 2. Visual Showcase

### Primary application preview

![Primary application preview](public/LOGO%20.png)

*Figure 1: The current Scholmsai project logo used by the application.*

### Additional visual references

| Preview | Description |
|---|---|
| ![Scholmsai logo](public/LOGO%20.png) | Existing project asset available in the repository |
| No screenshot asset | Interface screenshots are not currently stored in the repository |
| No architecture asset | Architecture is represented below using a Mermaid diagram |

### Architecture preview

```mermaid
flowchart LR
    U[Student, Instructor, or Admin] --> R[React 19 Interface]
    R --> DS[dataService]
    DS -->|REST, 3-second timeout| API[Express API]
    DS -->|Fallback| LS[(Browser LocalStorage)]
    API --> DB[(MongoDB via Mongoose)]
    R --> AI[Google GenAI SDK]
```

*Figure 2: Verified client, API, database, storage, and AI interactions.*

### Visual asset information

- Main interface: Role-specific React dashboards rendered in the landing page and student, instructor, and administrator views.
- Navigation: Header-based navigation with login, profile, preferences, support, theme, and role-dependent dashboard actions.
- Primary workflow: Sign in, access courses, complete lessons, take quizzes, track progress, and communicate with instructors.
- Responsive behavior: Tailwind-style utility classes are used throughout the UI, but responsive behavior has not been validated through an automated browser test.
- Design characteristics: Gold and charcoal branding, dark-mode state, modular cards, modal dialogs, dashboards, charts, and chat panels.

> The repository does not contain verified application screenshots or an architecture image. The logo is the only existing visual asset referenced here.

---

## 3. About the Project

### Project overview

Scholmsai is a React and TypeScript LMS prototype built as a college course-end semester project. It demonstrates academic course workflows and full-stack software development, including seeded users and courses, role-based dashboards, lesson and course management, progress state, quizzes, chat sessions, profile preferences, and AI-generated assistance.

### Problem statement

The project addresses the gap between static course interfaces and learning tools that can respond to individual preferences. It also provides an integrated environment for course administration and communication instead of requiring separate screens or services for basic LMS operations.

### Proposed solution

The frontend loads initial data through `dataService`. It prefers the Express API but falls back to `localStorage` and seeded in-memory data when the API is unavailable. Role-specific components then expose student learning workflows, instructor course and chat management, and administrator analytics and user management.

Google GenAI features are called from browser services for summaries, course recommendations, quizzes, quiz feedback, lesson rewriting, speech generation, system reports, support responses, and voice tutoring.

### Target audience

| Audience | Requirement | Relevant functionality |
|---|---|---|
| Student | Learn courses and track progress | Course enrollment, lessons, quizzes, certificates, bookmarks |
| Instructor | Manage assigned courses and communicate | Course creation, student chat, lesson management |
| Administrator | Manage users and inspect platform activity | User CRUD, role changes, course management, analytics |

### Project scope

**Included in the current implementation**

- Role-based student, instructor, and administrator interfaces
- Express CRUD routes for users, courses, progress, and chat sessions
- MongoDB models with an optional local MongoDB fallback
- Browser `localStorage` fallback and seeded demo data
- Gemini text, JSON, audio, and live voice integrations

**Partially implemented**

- Authentication is a demo/local login workflow rather than a verified secured identity system.
- AI features depend on a Gemini API key and external service availability.
- Instructor queries and chat behavior are implemented in the UI but are not backed by dedicated query routes.

**Outside the current implementation**

- Automated test suite
- CI/CD workflows
- Container or production hosting configuration
- Verified production-grade authentication and authorization

### Current implementation status

The repository is an active development prototype. Core UI and data flows are implemented, and the frontend build has a Vite build command. Database persistence and AI integrations are functional only when the required environment and services are configured.

---

## 4. Why This Project Matters

### Practical problem

Academic learners often use separate tools for lesson material, assessment, communication, progress, and AI tutoring. Educators also need one view for course activity and learner progress.

### Existing challenges

1. **Personalized learning:** Static lesson presentation does not adapt well to learning level or preferred explanation style.
2. **Fragmented workflows:** Enrollment, progress, quizzes, instructor communication, and administration can be distributed across disconnected tools.
3. **Prototype reliability:** A frontend-only LMS is limited without persistence, while adding a backend introduces configuration and availability concerns.

### Project approach

Scholmsai combines a React interface with role-aware modules and a small Express/MongoDB API. It also includes an offline fallback so the interface can remain usable when the backend is unavailable.

The implementation uses centralized TypeScript types, service functions, reusable components, and Gemini SDK calls with structured JSON responses where quizzes and recommendations are required.

### Expected benefits

| Area | Expected benefit | Implementation evidence |
|---|---|---|
| Learners | Personalized learning assistance | Preferences, adaptive lesson rewriting, quiz feedback |
| Educators | Course and learner oversight | Instructor dashboard and course/chat tools |
| Administrators | Centralized role and course management | Admin dashboard and CRUD routes |

### Limitations and practical considerations

Passwords are stored as demo fields and no password-hashing or server-issued session mechanism is currently implemented. CORS is open, API mutations are not protected by authentication middleware, and Gemini calls require a valid key. These constraints make the current build unsuitable for storing real student credentials or sensitive academic data without further hardening.

---

## 5. Key Features

### Feature 01 â€” Role-Based Dashboards

**Purpose:** Present users with workflows appropriate to their role.

**Description:** The application renders different dashboards for students, instructors, and administrators. A student can learn courses and track progress, instructors manage courses and chats, and administrators manage users and system analytics.

**How it works:**

1. A demo user is selected through the login screen or persisted browser session.
2. The application stores the selected numeric user ID in `localStorage`.
3. `App.tsx` renders the matching role dashboard.

**Technical implementation:** React state, `Role` enum, `App.tsx`, and role-specific dashboard components.

**User benefit:** Clear separation of student, instructor, and administrator workflows.

**Implementation status:** Implemented and partially verified from source.

### Feature 02 â€” Adaptive Learning Preferences

**Purpose:** Adapt lesson explanations and quizzes to learner preferences.

**Description:** Users can choose a learning level, learning style, tone, and pace. These preferences are used in Gemini prompts and persisted through the user profile.

**How it works:**

1. The user opens learning preferences.
2. The selected values are added to the current user object.
3. Lesson rewriting and quiz generation use the preferences.

**Technical implementation:** `LearningPreferencesModal.tsx`, `UserPreferences`, and `geminiService.ts`.

**User benefit:** Explanations can be presented in different formats and tones.

**Implementation status:** Implemented and requires a valid Gemini API key.

### Feature 03 â€” Quizzes and Progress

**Purpose:** Assess learning and persist completion.

**Description:** The platform generates three-option quizzes for lessons, accepts answers, requests personalized feedback, and stores completed lessons and quiz scores in progress records.

**How it works:**

1. The learner opens a quiz lesson.
2. Gemini generates structured questions.
3. Answers are scored and progress is updated.
4. Progress is sent to MongoDB or browser storage.

**Technical implementation:** `geminiService.ts`, `Progress` model, Express progress route, and React state.

**User benefit:** Immediate assessment and visible learner progress.

**Implementation status:** Implemented and not covered by automated tests.

### Feature 04 â€” Course and User Management

**Purpose:** Allow course and account administration.

**Description:** Administrators and instructors can create, update, or delete courses and users through dashboard actions; role changes and enrollment actions are supported in the frontend.

**How it works:**

1. A role-specific dashboard opens a management modal or control.
2. State and API requests are updated.
3. The data service sends the change to Express or browser storage.

**Technical implementation:** Admin and instructor dashboards, Express CRUD routes, Mongoose models.

**User benefit:** Centralized management of LMS entities.

**Implementation status:** Implemented with demo authorization controls.

### Feature 05 â€” AI Voice Tutor

**Purpose:** Provide real-time spoken academic assistance.

**Description:** The voice assistant connects to Gemini Live, streams microphone audio, receives generated PCM audio, and plays it through a browser audio context.

**How it works:**

1. The user grants microphone access.
2. The app opens a Gemini Live session.
3. PCM audio is encoded and streamed to the service.
4. Returned audio is decoded and queued for playback.

**Technical implementation:** `AIVoiceAssistant.tsx`, `liveService.ts`, Web Audio, and Gemini Live.

**User benefit:** Conversational spoken guidance.

**Implementation status:** Implemented and dependent on browser permissions and API access.

### Feature inventory

| Feature | Module | Status | Verification evidence |
|---|---|---|---|
| Role dashboards | `App.tsx`, dashboard components | Implemented | Source-level role branching |
| Course and enrollment | Student/instructor dashboards | Implemented | CRUD and state handlers |
| AI summaries | `geminiService.ts` | Implemented | Gemini text generation |
| Adaptive quizzes | `geminiService.ts` | Implemented | Structured Gemini JSON schema |
| Voice tutor | `AIVoiceAssistant.tsx` | Implemented | Gemini Live and Web Audio |
| Progress and certificates | Student dashboard and certificate modal | Implemented | Progress state and completion UI |
| Offline fallback | `dataService.ts` | Implemented | `localStorage` persistence |

### Supporting capabilities

- Recharts-based analytics for the administrator dashboard
- Course reviews and ratings
- Profile details and social links
- Dark/light theme persistence
- Chat sessions between students and instructors
- Printable completion certificates
- AI-generated system status reports

---

## 6. How It Works

### System execution overview

The browser application initializes through `index.tsx`, loads root application state, requests data from `/api/init`, and chooses online or offline mode. Once a user logs in, the application persists the numeric user ID and renders the role-appropriate dashboard.

### Primary execution lifecycle

```mermaid
flowchart TD
    A["Application starts"] --> B["Load data"]
    B --> C["API request to /api/init"]
    C --> D{"API reachable?"}
    D -->|Yes| E["Load MongoDB or seeded data"]
    D -->|No| F["Load initial data and localStorage"]
    E --> G["Restore saved user session"]
    F --> G
    G --> H["Render role dashboard"]
    H --> I["User performs LMS action"]
    I --> J["Update React state"]
    J --> K["Persist through API or localStorage"]
    K --> L["Refresh presented result"]
```

### Request processing

1. **Input:** Form controls, chat fields, lesson selections, and dashboard actions.
2. **Validation:** Component-level checks and Mongoose schema fields; validation is limited in many API routes.
3. **Processing:** React state handlers or Express route logic.
4. **Persistence:** MongoDB via Mongoose or browser `localStorage`.
5. **Response:** JSON API responses or updated React state.
6. **Error handling:** Fetch errors fall back locally; component functions and routes generally log or return HTTP errors.

### Component interaction

`App.tsx` owns shared user, course, progress, and chat state. Dashboard components receive state and callback functions, then update state through those callbacks. `dataService.ts` is the persistence boundary and chooses the API or local storage. Gemini services communicate directly with Google GenAI from the browser.

### Data lifecycle

Initial users, courses, and progress are defined in `initialData.ts`. On startup, the backend is queried and empty MongoDB collections may be seeded. User actions call Express CRUD routes or `localStorage` fallbacks, and role dashboards derive views from the shared state.

### Failure handling

The frontend aborts API requests after three seconds and returns to offline mode. MongoDB connection attempts fall back from Atlas to local MongoDB, and then keep the server running in a no-database state. Gemini service errors are logged and exposed as fallback messages or thrown errors in call sites.

---

## 7. Technology Stack

### Technology overview

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Language | TypeScript | ~5.8.2 | Typed frontend and service implementation |
| Frontend | React | 19.2.0 | Component-based interface |
| Frontend build | Vite | 6.2.0 | Development server and production build |
| Backend | Express | 5.2.1 | REST API server |
| Database | MongoDB + Mongoose | Mongoose 9.1.3 | Document persistence and schemas |
| Authentication | Demo local state | Not applicable | Numeric user-session persistence |
| AI API | Google GenAI SDK | 1.29.0 | Text, JSON, audio, and live AI features |
| Testing | No configured framework | Not applicable | No test suite is present |
| Deployment | No verified configuration | Not applicable | Local Node and Vite usage |

### Programming languages

- **TypeScript/TSX:** React components, application state, types, and browser services.
- **JavaScript:** Express server and Mongoose models.
- **HTML/CSS utility usage:** Vite entry markup and Tailwind-style utility classes.

### Frontend technologies

The frontend uses React 19, Vite, Recharts, browser `localStorage`, Web Audio, media devices, and typed components. Styling is primarily implemented with utility classes embedded in JSX.

### Backend technologies

The backend uses Node.js ES modules, Express 5, Mongoose 9, CORS, body-parser, dotenv, and Mongoose models for users, courses, progress, and chat sessions.

### Database and storage

MongoDB is optional through `MONGODB_URI`, with `LOCAL_MONGODB_URI` or `mongodb://127.0.0.1:27017/smartlms` as fallback. Browser `localStorage` supplies an offline persistence mode.

### External integrations

| Integration | Purpose | Connection method | Status |
|---|---|---|---|
| Google Gemini | Recommendations, quizzes, summaries, speech, support, and voice tutoring | `@google/genai` browser SDK | Implemented, key-dependent |
| MongoDB Atlas or local MongoDB | Persistent application data | Mongoose connection | Optional |

### Development and build tools

The repository uses npm, Vite, TypeScript, and the React Vite plugin. No lint, formatter, test, or CI scripts are configured in `package.json`.

---

## 8. Application Preview

### Interface overview

The interface starts with a landing and login flow, then presents role-specific dashboards. Core interface components include course cards, course details, instructor panels, analytics charts, profile and preference modals, chat windows, support and legal modals, certificates, and a voice assistant.

### Landing and Login

![Interface preview](public/LOGO%20.png)

**Purpose:** Introduce the platform and provide demo access.

**Main elements:**
- Landing page content
- Login form
- Registration form
- Server status indicator

**User interaction:** Users select or enter credentials; the application restores or creates browser-session state.

### Student, Instructor, and Administrator Dashboards

**Purpose:** Render role-specific learning and management functionality.

**Main elements:**
- Course cards and details
- Progress, quizzes, certificates, and bookmarks
- Instructor course and chat views
- Administrator users, courses, analytics, and reporting

**User interaction:** Users navigate tabs and modals, update state, and trigger API or Gemini operations.

### Responsive behavior

Responsive classes are used in the JSX, but no viewport matrix or browser screenshot verification is present in the repository.

### Non-visual project preview

The backend exposes health and initialization endpoints, including `GET /`, `GET /api/health`, and `GET /api/init`, plus CRUD routes for users, courses, progress, and chats.

---

## 9. Getting Started

### Prerequisites

Ensure the following are installed:

| Requirement | Minimum version | Purpose |
|---|---|---|
| Node.js | No version pinned | Runs Vite and Express |
| npm | Bundled with Node.js | Installs dependencies |
| MongoDB | Optional | Enables persistent server storage |
| Gemini API key | Required only for AI features | Calls Google GenAI |

Only include prerequisites actually required by the repository.

### Clone the repository

```bash
git clone https://github.com/TheOrionGD/Scholmsai.git
cd Scholmsai
```

### Install dependencies

```bash
npm install
```

### Environment configuration

Create a local environment file if Gemini or MongoDB is required:

```bash
# Windows PowerShell
New-Item -ItemType File -Path .env
```

Configure the required variables:

```env
GEMINI_API_KEY=your_gemini_api_key
MONGODB_URI=
LOCAL_MONGODB_URI=mongodb://127.0.0.1:27017/smartlms
PORT=5000
```

| Variable | Required | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | No for basic UI; yes for AI features | Injected as `process.env.API_KEY` by Vite |
| `MONGODB_URI` | No | Cloud MongoDB Atlas connection |
| `LOCAL_MONGODB_URI` | No | Local MongoDB fallback |
| `PORT` | No | Express server port, default `5000` |

Never commit real credentials or secrets.

### Database setup

Start MongoDB locally or configure `MONGODB_URI`. The server connects to Atlas first when configured, then attempts the local URI. When collections are empty, the frontend can seed initial users, courses, and progress through `/api/seed`.

```bash
# No migration command is defined.
# MongoDB collections are created by Mongoose and seed operations.
```

### Start the development environment

Run the backend:

```bash
node server/server.js
```

Run the frontend in another terminal:

```bash
npm run dev
```

Vite is configured for port `3000`; the Express server uses port `5000`.

### Build the application

```bash
npm run build
```

### Run tests

No automated test command is configured.

```bash
# No test suite is present in package.json.
```

### Verify installation

- Frontend: open the Vite URL, normally `http://localhost:3000`.
- API health: open `http://127.0.0.1:5000/api/health`.
- Offline mode: the frontend falls back to `localStorage` if the API cannot be reached.

### Troubleshooting

| Problem | Possible cause | Resolution |
|---|---|---|
| AI features fail | Missing or invalid Gemini key | Set `GEMINI_API_KEY` before starting Vite |
| API data does not load | Backend is not running or database is unavailable | Start `node server/server.js`; the UI will use offline storage |
| MongoDB connection fails | Wrong URI or MongoDB service stopped | Verify `MONGODB_URI` or start local MongoDB |
| Port conflict | Port `3000` or `5000` is occupied | Stop the conflicting process or update configuration |

---

## 10. How to Use

### Initial access

Open the Vite application and use the landing page to enter the demo login flow. Existing seeded users are available from `initialData.ts`.

### Authentication workflow

The login compares frontend state and persists the selected user ID in `localStorage`. Registration adds a browser user through `dataService`, while logout clears the selected user ID. This is demo authentication, not a verified server-side session.

### Main application workflow

1. Open the landing page.
2. Log in with a Student, Instructor, or Admin account.
3. View the role-specific dashboard.
4. Browse or manage courses.
5. Complete lessons or assessments.
6. Track progress or communicate with assigned users.

### Student workflow

**Purpose:** Learn, assess, and track progress.

**Instructions:**

1. Select an available course.
2. Open lessons and complete activities.
3. Generate or take a quiz.
4. Update learning preferences.
5. Print a certificate after completing the course.

**Expected output:** Updated lesson completion, quiz score, progress, and bookmark state.

**Error handling:** Backend failures fall back to browser storage.

### Instructor workflow

**Purpose:** Manage assigned courses and communicate with learners.

**Instructions:**

1. Open the instructor dashboard.
2. Create or view assigned courses.
3. Open student conversations.
4. Send a message or notification.

**Expected output:** Updated course state and chat session.

**Error handling:** Updates use the API first and browser storage as fallback.

### Role-based operations

| Role | Available actions | Restrictions |
|---|---|---|
| Student | Enroll, learn, bookmark, quiz, chat | Demo/local role selection |
| Instructor | Manage assigned courses and chats | Course assignment is numeric-ID based |
| Admin | Manage users, roles, courses, and analytics | No verified server authorization |

### Common usage scenarios

**Scenario 1 â€” Adaptive study**

The student selects preferences, opens an explanation, requests a rewrite or summary, and takes a generated quiz.

**Scenario 2 â€” Course administration**

An instructor creates a course or an administrator changes a user role and reviews dashboard analytics.

### Ending a session

Select logout. The application clears `smart_lms_current_user_id` and returns to the landing page.

---

## 11. Project Highlights

### Engineering highlights

- **Dual persistence:** API operations fall back to browser storage when the server is unreachable.
- **Typed data model:** Shared TypeScript interfaces describe users, courses, progress, lessons, chats, and AI responses.
- **Structured AI output:** JSON schemas guide Gemini quiz and recommendation responses.
- **Real-time voice support:** The browser streams PCM audio to and from Gemini Live.

### Important implementation decisions

| Decision | Reason | Technical impact |
|---|---|---|
| React 19 with Vite | Fast component development and build tooling | Browser SPA structure |
| MongoDB plus `localStorage` | Optional database persistence and offline resilience | Two persistence implementations |
| Gemini SDK in frontend | Direct access to text, JSON, audio, and live features | API key must be available to Vite |
| Numeric application IDs | Reuse simple seeded identity values | MongoDB models preserve numeric IDs |

### Distinctive capabilities

The repository combines LMS operations with adaptive AI lesson rewriting, structured quiz generation, personalized feedback, recommendations, support, speech generation, and live voice tutoring.

### Engineering challenges

The main implementation challenges include keeping frontend state synchronized with optional MongoDB persistence, handling backend and API failures, and generating strict AI JSON responses.

### Implementation status summary

| Area | Status | Notes |
|---|---|---|
| Frontend UI | Implemented | Role-specific React components |
| MongoDB API | Implemented | Optional database connection |
| Offline mode | Implemented | Browser `localStorage` fallback |
| Authentication | Prototype | Local/demo behavior |
| Testing | Missing | No test scripts or files configured |
| Deployment | Not verified | No CI/CD or container setup |

---

## 12. Technical Overview

### Project structure

```text
Scholmsai/
â”œâ”€â”€ App.tsx
â”œâ”€â”€ components/
â”‚   â”œâ”€â”€ AdminDashboard.tsx
â”‚   â”œâ”€â”€ StudentDashboard.tsx
â”‚   â”œâ”€â”€ InstructorDashboard.tsx
â”‚   â””â”€â”€ ...
â”œâ”€â”€ services/
â”‚   â”œâ”€â”€ dataService.ts
â”‚   â”œâ”€â”€ geminiService.ts
â”‚   â””â”€â”€ liveService.ts
â”œâ”€â”€ server/
â”‚   â”œâ”€â”€ models.js
â”‚   â””â”€â”€ server.js
â”œâ”€â”€ public/
â”‚   â””â”€â”€ LOGO .png
â”œâ”€â”€ documents/
â”œâ”€â”€ constants.ts
â”œâ”€â”€ initialData.ts
â”œâ”€â”€ types.ts
â”œâ”€â”€ package.json
â”œâ”€â”€ vite.config.ts
â””â”€â”€ README.md
```

### Module responsibilities

| Module | Responsibility | Main implementation |
|---|---|---|
| App shell | Shared state and role routing | `App.tsx` |
| Dashboards | Role-specific workflows | `components/` |
| Data service | API and offline persistence | `services/dataService.ts` |
| AI services | Gemini text, JSON, audio, and live features | `services/geminiService.ts`, `services/liveService.ts` |
| Backend | REST and MongoDB integration | `server/server.js`, `server/models.js` |

### Internal architecture

React components call shared callbacks owned by `App.tsx`. `dataService.ts` acts as the persistence adapter. Express routes access Mongoose models. Gemini calls are isolated in frontend service modules.

### Data flow

Seed data or MongoDB data enters through `/api/init`. The frontend normalizes it into React state. User mutations update state and call persistence methods. API failures trigger browser storage operations.

### API interaction

The frontend calls `http://127.0.0.1:5000/api` and uses fetch with a three-second abort timeout. Express exposes health, initialization, seed, and CRUD routes.

### Database interaction

Mongoose schemas represent users, courses, lessons, reviews, progress, chat messages, and chat sessions. Server routes use `find`, `findOneAndUpdate`, `insertMany`, and `deleteMany`.

### State and processing

React `useState`, `useEffect`, and callback props manage application state. Browser storage persists identity and offline data. Gemini requests perform external processing.

### Configuration management

Vite loads environment variables and exposes `GEMINI_API_KEY` to frontend code as `process.env.API_KEY`. Express loads dotenv variables for database and port configuration.

### Important implementation constraints

- The frontend API URL is fixed to `127.0.0.1:5000`.
- The server does not enforce authentication middleware.
- The Gemini key is exposed to browser bundles.
- No migration or schema setup script is provided.
- No test suite or CI workflow is present.

---

## 13. Security and Reliability

### Authentication

Authentication is implemented as demo login against frontend/seeded users and browser-session persistence. It is not a secure server-side identity system.

### Authorization

Role values separate dashboard views in React, but Express routes do not validate the current role or authenticated identity.

### Input validation

React components perform selected form checks. Mongoose schemas mark limited fields as required, and API routes return some 400 responses. Request validation is not comprehensive.

### Secret management

Gemini and MongoDB values are intended to be supplied through environment variables. Real credentials must not be committed. The Vite configuration injects the Gemini key into frontend code, so it is not server-secret material.

### Data protection

No password hashing, encryption-at-rest policy, or encrypted session mechanism is implemented in the repository.

### Error handling

The frontend catches API and Gemini failures; the Express server logs database and route errors and returns JSON errors where handled.

### Dependency security

There is no repository-configured dependency audit or security scan. Dependency versions are pinned by npm's package manifest ranges and lockfile.

### Reliability considerations

Reliability features include API timeouts, offline storage fallback, MongoDB Atlas/local fallback, and limited Gemini fallback messages. Retries, queueing, backups, and health monitoring beyond the health endpoint are not implemented.

### Known limitations

- Demo credentials and user state are not production authentication.
- CORS is open to all origins.
- Mutation routes are unprotected.
- Passwords are not hashed.
- Gemini and MongoDB availability are external dependencies.
- AI output should be verified before use for critical academic decisions.

---

## 14. Testing and Deployment

### Testing strategy

No automated unit, integration, or end-to-end test strategy is configured in the repository.

### Test inventory

| Test area | Framework or method | Coverage | Verification status |
|---|---|---|---|
| Frontend components | None configured | Not available | Not verified |
| Express routes | None configured | Not available | Not verified |
| Gemini integrations | None configured | Not available | Not verified |
| Build | Vite build command | Bundle generation | Script available |

### Execute tests

```bash
# No automated test command is configured.
npm run build
```

### Build verification

```bash
npm run build
```

### CI/CD

No GitHub Actions workflows or CI/CD configuration are present in the repository.

### Deployment architecture

The repository assumes local Vite and Node processes. There is no verified Docker, cloud, reverse proxy, or hosted deployment configuration.

### Deployment procedure

1. Configure `GEMINI_API_KEY`, MongoDB variables, and `PORT`.
2. Install dependencies with `npm install`.
3. Build the frontend with `npm run build`.
4. Start Express and serve or separately deploy the Vite build.

### Operational verification

The available health endpoint is `GET /api/health`. The root route also reports database connection status.

### Deployment limitations

Serving of the built frontend is not integrated into `server.js`, the API URL is hard-coded, and no production process manager or environment-specific deployment setup is provided.

---

## 15. Future Improvements

### Planned technical improvements

1. **Secure authentication:** Add hashed passwords, server-issued sessions or JWTs, and protected API routes.
2. **Role authorization:** Enforce permission checks on every mutation, not only in React components.
3. **Automated testing:** Add unit and end-to-end coverage for login, CRUD, progress, fallback, and AI response parsing.
4. **Backend AI proxy:** Move AI API calls to Express so browser bundles do not receive secrets.

### Architecture improvements

Introduce environment-based API configuration, a dedicated data access layer, request validation middleware, and a production frontend serving strategy.

### Feature improvements

Add real user enrollment management, instructor lesson editing, query status persistence, notifications, pagination, search, file storage, and server-side analytics.

### Testing improvements

Add Vitest or a comparable runner, React component testing, Express integration tests, and Playwright browser tests.

### Security improvements

Restrict CORS, hash passwords, validate requests, add rate limits, audit dependencies, manage secrets outside browser code, and protect data endpoints.

### Lessons Learned

This semester project demonstrates that a complete learning platform requires coordinated work across interface design, state management, database modeling, API integration, and external AI services.

Specific lessons include the importance of resilient fallbacks, structured AI responses, role-aware UI design, shared TypeScript contracts, and keeping prototype features separate from production-security requirements.

---

## 16. Skills Demonstrated

### Technical skills

| Skill | Application in this project | Evidence |
|---|---|---|
| React and TypeScript | Stateful role-based interfaces | `App.tsx`, dashboard components |
| Node.js and Express | REST API implementation | `server/server.js` |
| MongoDB and Mongoose | Data persistence and schemas | `server/models.js` |
| Google GenAI | Generative text, JSON, audio, and live AI | `services/geminiService.ts`, `services/liveService.ts` |
| Frontend tooling | Vite build and development configuration | `vite.config.ts`, `package.json` |

### Engineering skills

- Full-stack system integration
- Role-based interface design
- Database schema modeling
- API and offline fallback design
- Structured external-service integration
- Technical documentation

### Problem-solving

The project addresses offline reliability with browser storage, database startup with Atlas/local fallback, and AI response variability with JSON schema declarations and JSON cleanup.

### Practical development experience

The repository demonstrates work with React state, shared callback architecture, REST CRUD, Mongoose persistence, environment configuration, browser media APIs, and external AI SDKs.

---

## 17. Author Profile

### Project author

**Godfrey T R**

The repository license identifies Godfrey T R as the copyright holder. Verified GitHub repository data identifies TheOrionGD as the repository owner.

### Profiles

- GitHub: [https://github.com/TheOrionGD](https://github.com/TheOrionGD)
- LinkedIn: [https://www.linkedin.com/in/theoriongd/](https://www.linkedin.com/in/theoriongd/)

### Project contribution

The available repository evidence identifies TheOrionGD as the repository owner and administrator, but it does not provide a source-verified breakdown of individual implementation responsibilities.

### Repository contributors

The following repository collaborators were supplied and should retain GitHub attribution:

| Contributor | GitHub profile | Repository role |
|---|---|---|
| TheOrionGD | [https://github.com/TheOrionGD](https://github.com/TheOrionGD) | Admin, accepted |
| GRISH-SWIZZ | [https://github.com/GRISH-SWIZZ](https://github.com/GRISH-SWIZZ) | Write, accepted |
| HARIHAR1406 | [https://github.com/HARIHAR1406](https://github.com/HARIHAR1406) | Write, accepted |
| Girijesh26 | [https://github.com/Girijesh26](https://github.com/Girijesh26) | Write, accepted |

---

## 18. License and Acknowledgements

### License

This project is distributed under the **MIT License**.

See the [LICENSE](LICENSE) file for complete licensing terms.

### Third-party acknowledgements

| Resource | Purpose | Attribution or license |
|---|---|---|
| React | UI library | Open source |
| Vite | Frontend build tool | Open source |
| Express | Backend framework | Open source |
| Mongoose | MongoDB modeling | Open source |
| Recharts | Dashboard charts | Open source |
| Google GenAI SDK | Gemini integrations | Google service terms and SDK license |

### Assets and references

The repository includes [public/LOGO .png](public/LOGO%20.png). No external dataset or third-party documentation asset is explicitly required by the source.

### Final note

Scholmsai is a working academic prototype that combines LMS functionality, offline fallback, MongoDB persistence, and Google Gemini capabilities. Production authentication, authorization, testing, deployment automation, and secret-management improvements remain required before sensitive real-world use.

---

<p align="center">
  <sub>Powered by React, Vite, Express, MongoDB, and Google GenAI Â· Developed and maintained by <a href="https://github.com/TheOrionGD">TheOrionGD</a></sub>
</p>

<p align="center">
  <sub>Part of TheOrionGD Product Line Â· Scholmsai</sub>
</p>

---

## Academic Course Context

This project was built for the following academic course/milestone:

| Field | Details |
|---|---|
| **Semester** | SEM-5 |
| **Course Code** | `CSB1303` |
| **Course Name** | Object Oriented Analysis and Design |
| **Credits** | 4 |
| **Result / Status** | A (Pass) |

---

## 19. Academic Course Mapping

This project was developed as part of the academic coursework undertaken during the Bachelor of Engineering in Computer Science and Engineering.

| Academic Detail | Information |
|---|---|
| Semester | SEM-5 |
| Course Code | CSB1303 |
| Course Name | Object Oriented Analysis and Design |
| Project Directory | Scholmsai |

### Academic Context

Scholmsai applies **Object Oriented Analysis and Design (`CSB1303`)** by modeling distinct domain actors (Student, Instructor, Administrator) and modularizing course, lesson, progress, and chat entities across TypeScript interfaces, Mongoose models, and a `dataService` abstraction with `localStorage` fallback.

### Concepts Applied

- Role-Based Domain Modeling (separate workflows and permissions for Students, Instructors, and Administrators)
- Layered Service Abstraction (`dataService` decoupling the React 19 UI from Express/MongoDB and `localStorage`)
- Modular Component & Model Design (TypeScript interfaces and Mongoose schemas for courses, progress, and chat)
