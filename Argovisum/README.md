<table align="center" width="100%">
  <tr>
    <td align="center" style="border: 2px solid #C9A227; padding: 28px; background-color: #414A4C;">
      <h1 align="center"><strong>Argovisum</strong></h1>
      <p align="center">
        <em>A Mixed Reality (AR) algorithm visualizer and gamified computer science learning platform that projects interactive 3D algorithm representations into physical space alongside synchronized code tracing, quizzes, and offline-first progress tracking.</em>
      </p>
    </td>
  </tr>
</table>


<p align="center">
  [![License](https://img.shields.io/badge/License-MIT-C9A227?style=flat-square)](LICENSE)
  [![Status](https://img.shields.io/badge/Status-Active%20Development-C0C0C0?style=flat-square)]()
  [![Technology](https://img.shields.io/badge/Built%20With-Kotlin%20%2B%20Jetpack%20Compose%20%2B%20Node.js-D4AF77?style=flat-square)]()
</p>

<p align="center">
  <strong>Interactive 3D AR algorithm visualization, step-by-step code tracing, gamified quizzes, and offline-first sync for Computer Science learners.</strong>
</p>

---

## 1. Project Title and Tagline

### Argovisum

**Argovisum** is a Mixed Reality (AR) algorithm visualizer and gamified computer science learning platform developed by **Team IDIAN FUTURE** (XRIC Product Line from KRCT). It combines a native Android Jetpack Compose + ARCore/SceneView client (`:app`), a Kotlin Multiplatform shared module (`:shared`), a Node.js/Express + MongoDB REST API (`server/`), and a static conceptual landing page (`landing-page/`).


| Project information | Details |
|---|---|
| Project name | Argovisum |
| Project category | Mobile Application (Android AR) + Backend REST API + Static Landing Page |
| Primary domain | Computer Science Education / Mixed Reality (AR) |
| Development status | Active Development (Core features implemented; OAuth & filtered leaderboard partial) |
| Primary language | Kotlin (`2.2.10`), JavaScript (Node.js) |
| Main framework | Jetpack Compose, SceneView AR (`2.2.1`), Express (`4.19.2`), Mongoose (`8.4.1`) |
| Repository | [https://github.com/TheOrionGD/Argovisum](https://github.com/TheOrionGD/Argovisum) |
| License | MIT License |

### Project identity

Unlike static 2D algorithm visualizers or text-only coding platforms, Argovisum bridges abstract algorithmic logic and spatial intuition by rendering 3D algorithm representations in physical space via ARCore/SceneView while synchronizing step-by-step code execution, Big-O formula overlays, algorithm comparisons, and an interactive code sandbox.

The repository is structured as a multi-component system:
- **Android Client (`:app`)**: Native Android application built with Jetpack Compose, Hilt, Room, Retrofit, WorkManager, and SceneView AR.
- **Shared KMP Module (`:shared`)**: Kotlin Multiplatform module targeting Android and iOS (`Platform.kt`).
- **Backend API (`server/`)**: Node.js + Express + MongoDB REST service handling authentication, algorithm catalogs, quizzes, study sessions, and leaderboards.
- **Landing Page (`landing-page/`)**: Static HTML/CSS/JS conceptual showcase.

### Project objectives

1. Project interactive 3D algorithm representations into physical space using ARCore/SceneView.
2. Provide synchronized code tracing, formula overlays, algorithm comparisons, and an interactive code sandbox.
3. Support offline-first study with Room local persistence and WorkManager background synchronization.
4. Motivate learners through XP, levels, daily study-minute goals, tiered badges (Bronze, Silver, Gold), and a global leaderboard.

---

## 2. Visual Showcase

### Primary application preview

<p align="center">
  <img src="app/src/main/ic_launcher-playstore.png" alt="Argovisum Application Icon" width="180" />
</p>

*Figure 1: Argovisum application launcher icon (`app/src/main/ic_launcher-playstore.png`).*

### Additional visual references

| Preview | Description |
|---|---|
| <img src="app/src/main/assets/brand_logo.png" alt="Brand Logo" width="120" /> | Argovisum brand logo bundled in Android assets (`app/src/main/assets/brand_logo.png`). |
| <img src="landing-page/brand_logo.png" alt="Landing Page Logo" width="120" /> | Brand logo used on the static conceptual landing page (`landing-page/brand_logo.png`). |

### Architecture preview

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#1F1F1F', 'primaryTextColor': '#F5F5F5', 'primaryBorderColor': '#C9A227', 'lineColor': '#C0C0C0', 'secondaryColor': '#2B2B2B', 'tertiaryColor': '#D4AF77'}}}%%
flowchart LR
    subgraph Android["Android Client (:app)"]
        UI["Jetpack Compose UI\n(Auth, Dashboard, AR, Quiz, Profile)"]
        VM["ViewModels & UseCases"]
        REPO["Repositories"]
        ROOM["Room DB\n(AppDatabase)"]
        WM["WorkManager\n(SessionSyncWorker)"]
        AR["SceneView AR\n(ARVisualizerScreen)"]
    end

    subgraph KMP["Shared Module (:shared)"]
        PLAT["Platform Abstraction"]
    end

    subgraph Backend["Backend API (server/)"]
        EXP["Express 4.19.2\nREST Routes"]
        JWT["JWT Auth Middleware"]
        MONGO["MongoDB\n(Mongoose 8.4.1)"]
    end

    UI --> VM --> REPO
    UI --> AR
    REPO --> ROOM
    REPO -->|Retrofit + OkHttp| EXP
    WM --> ROOM
    WM -->|Background Sync| EXP
    EXP --> JWT --> MONGO
    Android --> KMP
```

*Figure 2: Verified high-level system architecture across `:app`, `:shared`, and `server/`.*

### Visual asset information

- Main interface: Material 3 Jetpack Compose screens with bottom navigation (`BottomNavigation.kt`) across Home, Algorithms, Quiz, Leaderboard, and Profile.
- Navigation: Centralized Jetpack Navigation Compose graph (`Navigation.kt`, `Route.kt`) supporting splash, onboarding, auth, visualizer, quiz, and profile flows.
- Primary workflow: Select an algorithm → launch AR 3D visualization / Code Tracer / Formula Overlay / Comparison / Sandbox → complete Quiz → earn XP & Badges → sync Study Session.
- Responsive behavior: Material 3 adaptive layouts on Android (`minSdk = 25`, `targetSdk = 37`); static landing page (`landing-page/styles.css`) for web showcase.
- Design characteristics: Custom Material 3 theme (`ui/theme/Color.kt`, `Theme.kt`, `Type.kt`) with dedicated AR telemetry and overlay screens.

---

## 3. About the Project

### Project overview

Argovisum addresses the gap between abstract computer science theory and intuitive spatial understanding. Developed by **Team IDIAN FUTURE**, the platform pairs an Android AR client with a persistent Node.js/MongoDB backend so students can visualize sorting, searching, and graph algorithms in 3D space, trace execution line-by-line, test their understanding through quizzes, and track study streaks even when offline.

### Problem statement

Computer science students and self-taught developers often struggle to build mental models of abstract algorithms from static 2D diagrams or textbook pseudocode. Without interactive step-by-step code tracing and spatial visualization, connecting source code to memory state and Big-O complexity remains challenging.

### Proposed solution

Argovisum provides:
- **3D AR Visualization**: Renders algorithm structures in physical space using `io.github.sceneview:arsceneview`.
- **Interactive Learning Tools**: Synchronized `CodeTracerScreen`, `FormulaOverlayScreen`, `AlgorithmComparisonScreen`, `CodeSandboxScreen`, and `DiagnosticsScreen`.
- **Gamified Progression**: XP accumulation, level-ups, daily study-minute goals, tiered badges (Bronze, Silver, Gold), and a top-50 global leaderboard.
- **Offline-First Architecture**: Local Room database (`AppDatabase`) with `SessionSyncWorker` (WorkManager) for background synchronization when connectivity returns.

### Target audience

| Audience | Requirement | Relevant functionality |
|---|---|---|
| CS Students | Intuitive mental models of DSA | AR 3D Visualizer, Code Tracer, Formula Overlay |
| Self-Taught Developers | Practical complexity & code understanding | Algorithm Comparison, Code Sandbox, Quizzes |
| Interview Candidates | Rapid recall & knowledge verification | Quiz Arena, Feedback, Trophy Room, Leaderboard |
| Educators & Tutors | Engaging classroom/lab demonstrations | ARCore 3D projection, Diagnostics & Telemetry |

### Project scope

**Included in the current implementation**

- Email/username registration and login with `bcryptjs` password hashing and 30-day JWTs.
- Onboarding flow saving `enrolledDomains` and `dailyGoalMinutes`.
- Algorithm catalog (`GET /api/algorithms`, `GET /api/algorithms/:id`) and local `AlgorithmEngine`.
- AR 3D visualizer (`ARVisualizerScreen.kt`), Code Tracer, Formula Overlay, Comparison, and Sandbox screens.
- Quiz arena, feedback, results, XP/level calculation, and Bronze/Silver/Gold badge unlocking.
- Offline-first Room persistence (`UserEntity`, `BadgeEntity`, `SessionEntity`) and WorkManager sync (`SessionSyncWorker.kt`).
- Global top-50 leaderboard (`GET /api/leaderboard`).

**Partially implemented**

- OAuth 2.0 login (`GET /api/auth/google` and `GET /api/auth/github` return skeleton placeholder URLs with `YOUR_CLIENT_ID`).
- Filtered leaderboard (`timeRange` and `domain` query parameters on `GET /api/leaderboard` are planned).

**Outside the current implementation**

- Full iOS UI implementation (only `:shared` KMP `Platform.ios.kt` scaffold is present).
- Automated CI/CD pipelines and comprehensive unit/UI test suites.

### Current implementation status

Core end-to-end flows—authentication, onboarding, algorithm catalog, AR visualization, code tracing, quizzes, Room caching, WorkManager session sync, and leaderboard—are implemented across `:app` and `server/`. OAuth 2.0 providers and leaderboard filtering remain partial/planned.

---

## 4. Why This Project Matters

### Practical problem

Understanding how algorithms mutate data structures in memory and why their time/space complexities behave differently across input sizes is one of the steepest learning curves in computer science.

### Existing challenges

1. **Static Learning Materials:** Textbooks and 2D slides cannot convey dynamic, multi-dimensional state transitions.
2. **Disconnected Theory & Code:** Learners often memorize Big-O notation without seeing how specific lines of code drive operations.
3. **Low Engagement & Connectivity Constraints:** Traditional study tools lack gamified feedback loops and fail when learners are offline.

### Project approach

Argovisum combines ARCore/SceneView 3D rendering with Clean Architecture (Domain, Data, Presentation), Hilt dependency injection, Room local caching, and a lightweight Express/MongoDB backend.

### Expected benefits

| Area | Expected benefit | Implementation evidence |
|---|---|---|
| Spatial Comprehension | Stronger mental models of data structures | `ARVisualizerScreen.kt`, `ArAssetLoader.kt` |
| Code-to-Complexity Link | Clear mapping between code lines and Big-O | `CodeTracerScreen.kt`, `FormulaOverlayScreen.kt` |
| Offline Continuity | Uninterrupted study without network | `AppDatabase.kt`, `SessionSyncWorker.kt` |
| Learner Motivation | Sustained engagement via XP and badges | `QuizArenaScreen.kt`, `TrophyRoomScreen.kt`, `LeaderboardScreen.kt` |

### Limitations and practical considerations

- `server/server.js` currently calls `require('dotenv').config({ path: './Android' })` (referencing a deleted file), so developers must update that path to `.env` or inject environment variables directly.
- Automated test coverage is minimal (`ExampleUnitTest.kt`, `ExampleInstrumentedTest.kt`, and `server/test-db.js`).

---

## 5. Key Features

### Feature 01 — Mixed Reality (AR) Algorithm Visualizer

**Purpose:** Project interactive 3D algorithm representations into the user's physical environment.

**Description:** Uses `io.github.sceneview:arsceneview` (`2.2.1`) to render 3D algorithm assets (`3d_assets.json`) with telemetry diagnostics.

**How it works:**
1. User selects an algorithm from `AlgorithmSelectionScreen`.
2. `ArAssetLoader` loads 3D asset definitions.
3. `ARVisualizerScreen` initializes SceneView AR and renders the interactive 3D scene.

**Technical implementation:** `ARVisualizerScreen.kt`, `ArAssetLoader.kt`, `DiagnosticsScreen.kt`, `sceneview-ar`.

**User benefit:** Transforms abstract data structures into tangible 3D objects in physical space.

**Implementation status:** `IMPLEMENTED_AND_VERIFIED`

### Feature 02 — Code Tracer, Formula Overlay, Comparison & Sandbox

**Purpose:** Connect algorithm source code, mathematical complexity, and runtime behavior.

**Description:** Provides synchronized step-by-step code execution, Big-O formula overlays, side-by-side algorithm comparisons, and an interactive code sandbox.

**How it works:**
1. `AlgorithmEngine` / `GetSimulationStepsUseCase` generates `VisualStep` states.
2. `CodeTracerScreen` highlights active execution steps alongside `FormulaOverlayScreen`.
3. `AlgorithmComparisonScreen` and `CodeSandboxScreen` allow comparative analysis and experimentation.

**Technical implementation:** `CodeTracerScreen.kt`, `FormulaOverlayScreen.kt`, `AlgorithmComparisonScreen.kt`, `CodeSandboxScreen.kt`, `AlgorithmEngine.kt`.

**User benefit:** Builds direct intuition between code statements and algorithmic complexity.

**Implementation status:** `IMPLEMENTED_AND_VERIFIED`

### Feature 03 — Gamified Quizzes, XP & Tiered Badges

**Purpose:** Reinforce learning through interactive assessments and rewards.

**Description:** Users answer algorithm quizzes, receive immediate feedback, earn XP, level up, and unlock Bronze, Silver, or Gold badges on 100% accuracy.

**How it works:**
1. `QuizViewModel` fetches questions via `GetQuizQuestionsUseCase` (`GET /api/quizzes/:algorithmId` or local `question_bank.json`).
2. `QuizArenaScreen` presents questions and `QuizFeedbackScreen` / `QuizResultsScreen` display outcomes.
3. `POST /api/quizzes/submit` persists scores, awards XP, and unlocks tiered badges.

**Technical implementation:** `QuizViewModel.kt`, `QuizArenaScreen.kt`, `server/routes/quizzes.js`, `BadgeEntity.kt`.

**User benefit:** Encourages mastery and repeat practice through tangible progression.

**Implementation status:** `IMPLEMENTED_AND_VERIFIED`

### Feature 04 — Offline-First Persistence & Background Sync

**Purpose:** Ensure study sessions and user progress are preserved without internet access.

**Description:** Stores user profiles, badges, and study sessions in Room (`AppDatabase`) and synchronizes pending sessions to MongoDB via WorkManager.

**How it works:**
1. Study sessions are recorded locally in `SessionEntity` via `SessionDao`.
2. `SyncManager` enqueues `SessionSyncWorker` (`WorkManager`).
3. `SessionSyncWorker` posts unsynced sessions to `POST /api/user/sessions` when network is available.

**Technical implementation:** `AppDatabase.kt`, `SessionDao.kt`, `SessionSyncWorker.kt`, `SyncManager.kt`.

**User benefit:** Enables reliable learning in offline or low-connectivity environments.

**Implementation status:** `IMPLEMENTED_AND_VERIFIED`

### Feature 05 — Global Leaderboard & Profile Management

**Purpose:** Foster community competition and track personal learning goals.

**Description:** Displays top 50 users ranked by `totalXp` and manages user domains, daily goals, stats, and trophy room.

**How it works:**
1. `LeaderboardViewModel` fetches rankings from `GET /api/leaderboard`.
2. `ProfileViewModel` manages `ProfileSetupScreen`, `ProfileDomainsScreen`, `UserStatsScreen`, `AchievementsScreen`, and `TrophyRoomScreen`.

**Technical implementation:** `LeaderboardScreen.kt`, `LeaderboardViewModel.kt`, `server/routes/leaderboard.js`, `server/routes/user.js`.

**User benefit:** Provides clear visibility into personal milestones and peer standings.

**Implementation status:** `IMPLEMENTED_AND_VERIFIED` (Leaderboard filters are `PARTIALLY_IMPLEMENTED`)

### Feature inventory

| Feature | Module | Status | Verification evidence |
|---|---|---|---|
| JWT Authentication & Onboarding | `:app`, `server/` | Implemented | `AuthViewModel.kt`, `server/routes/auth.js` |
| AR 3D Algorithm Visualizer | `:app` | Implemented | `ARVisualizerScreen.kt`, `ArAssetLoader.kt` |
| Code Tracer & Formula Overlay | `:app` | Implemented | `CodeTracerScreen.kt`, `FormulaOverlayScreen.kt` |
| Algorithm Comparison & Sandbox | `:app` | Implemented | `AlgorithmComparisonScreen.kt`, `CodeSandboxScreen.kt` |
| Gamified Quizzes & Badges | `:app`, `server/` | Implemented | `QuizArenaScreen.kt`, `server/routes/quizzes.js` |
| Offline Room + WorkManager Sync | `:app` | Implemented | `AppDatabase.kt`, `SessionSyncWorker.kt` |
| Global Leaderboard (Top 50) | `:app`, `server/` | Implemented | `LeaderboardScreen.kt`, `server/routes/leaderboard.js` |
| OAuth 2.0 (Google / GitHub) | `server/` | Partial (Skeleton) | `server/routes/auth.js` |
| Leaderboard Time/Domain Filters | `:app`, `server/` | Planned | `FilterBottomSheet.kt`, `server/routes/leaderboard.js` |

### Supporting capabilities

- JWT token persistence via `TokenManager.kt`.
- Mock repositories (`MockAuthRepository`, `MockAlgorithmRepository`, `MockQuizRepository`, `MockLeaderboardRepository`, `MockProfileRepository`) for offline/development fallback.
- Database seeding script (`server/seed.js`) for initial algorithms and quizzes.

---

## 6. How It Works

### System execution overview

1. **Android Client Startup**: `ArgovisumApp` initializes Hilt DI, Room (`AppDatabase`), and `SyncManager`. `MainActivity` hosts the Jetpack Navigation Compose graph starting at `SplashScreen`.
2. **Backend Server Startup**: `server/server.js` loads environment variables, configures Express middleware (`cors`, `morgan`, `express.json`), mounts `/api/*` routes, connects to MongoDB via Mongoose, and listens on `PORT` (default `5000`).

### Primary execution lifecycle

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#1F1F1F', 'primaryTextColor': '#F5F5F5', 'primaryBorderColor': '#C9A227', 'lineColor': '#C0C0C0', 'secondaryColor': '#2B2B2B', 'tertiaryColor': '#D4AF77'}}}%%
flowchart TD
    A["SplashScreen"] --> B{"Token Present?"}
    B -- No --> C["Onboarding / Login / Register"]
    C --> D["POST /api/auth/login or register"]
    D --> E["Save JWT in TokenManager"]
    B -- Yes --> F["HomeScreen / Dashboard"]
    E --> F
    F --> G["Select Algorithm"]
    G --> H["ARVisualizer / CodeTracer / Sandbox"]
    H --> I["QuizArena -> POST /api/quizzes/submit"]
    I --> J["Save Session in Room (SessionEntity)"]
    J --> K["SessionSyncWorker -> POST /api/user/sessions"]
```

### Request processing

1. **Input:** User interactions in Jetpack Compose screens or HTTP JSON payloads to Express routes.
2. **Validation:** Client-side form validation in ViewModels; server-side JWT verification (`server/middleware/auth.js`) and Mongoose schema validation.
3. **Processing:** Domain UseCases (`GetAlgorithmsUseCase`, `GetSimulationStepsUseCase`, `GetQuizQuestionsUseCase`, `GetLeaderboardUseCase`) and Express route handlers.
4. **Persistence:** Room (`UserDao`, `BadgeDao`, `SessionDao`) on Android; MongoDB (`User`, `Algorithm`, `Quiz`, `Score`, `Session`, `Badge`) on backend.
5. **Response:** Kotlin `StateFlow` UI state updates on Android; JSON responses with HTTP status codes on backend.
6. **Error handling:** `try/catch` blocks in Repositories and Express routes returning structured error messages.

### Component interaction

The Android `:app` communicates with `server/` over HTTP/JSON using Retrofit (`2.9.0`) and OkHttp (`4.12.0`) with `BuildConfig.BASE_URL` (defaulting to `http://10.0.2.2:5000/` for Android emulator).

### Data lifecycle

Data enters via user registration, onboarding, quiz submissions, and study sessions; it is cached locally in Room (`AppDatabase`), synchronized asynchronously by `SessionSyncWorker`, and persisted in MongoDB.

### Failure handling

When the backend is unreachable, Room provides cached user, badge, and session data, while `SessionSyncWorker` defers session uploads until network connectivity is restored.

---

## 7. Technology Stack

### Technology overview

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Language (Client) | Kotlin | `2.2.10` | Android & KMP `:shared` development |
| Language (Backend) | JavaScript (Node.js) | — | REST API server |
| Frontend (Mobile) | Jetpack Compose + Material 3 | BOM `2026.02.01` | Declarative Android UI |
| AR / 3D | SceneView AR (`arsceneview`) | `2.2.1` | 3D algorithm rendering in AR |
| Backend | Express.js | `4.19.2` | HTTP routing and middleware |
| Database (Remote) | MongoDB + Mongoose | `8.4.1` | Cloud/remote document persistence |
| Database (Local) | Android Room | `2.7.2` | Offline-first SQLite persistence |
| DI & Async | Hilt / WorkManager | `2.59.2` / `2.9.0` | Dependency injection & background sync |
| Networking | Retrofit / OkHttp | `2.9.0` / `4.12.0` | REST API client & logging |
| Authentication | JWT (`jsonwebtoken`) + `bcryptjs` | `9.0.2` / `2.4.3` | 30-day tokens & password hashing |
| Testing | JUnit / Espresso / Kotlin Test | `4.13.2` / `3.7.0` / `2.2.10` | Unit & instrumented test templates |

### Programming languages

- **Kotlin (`2.2.10`)**: Used for `:app` (Android) and `:shared` (KMP).
- **JavaScript (Node.js)**: Used for `server/` REST API and `landing-page/app.js`.
- **HTML5 / CSS3**: Used for `landing-page/index.html` and `landing-page/styles.css`.

### Frontend technologies

- **Jetpack Compose** with Material 3, Navigation Compose (`2.8.5`), Hilt Navigation Compose (`1.2.0`), and Material Icons Extended.
- **SceneView AR (`2.2.1`)** for ARCore-based 3D rendering.

### Backend technologies

- **Express (`4.19.2`)**, **Cors (`2.8.5`)**, **Morgan (`1.10.0`)**, **Dotenv (`16.4.5`)**, **Bcryptjs (`2.4.3`)**, **Jsonwebtoken (`9.0.2`)**, and **PptxGenJS (`4.0.1`)**.

### Database and storage

- **MongoDB** via **Mongoose (`8.4.1`)** with models: `User`, `Algorithm`, `Quiz`, `Score`, `Session`, `Badge`.
- **Room (`2.7.2`)** on Android with entities: `UserEntity`, `BadgeEntity`, `SessionEntity`.

### External integrations

| Integration | Purpose | Connection method | Status |
|---|---|---|---|
| MongoDB Atlas / Local | Primary backend data store | Mongoose URI (`MONGODB_URI`) | Implemented |
| Google / GitHub OAuth | Social login | OAuth 2.0 redirect URLs | Partial (Skeleton) |

### Development and build tools

- **Gradle** (`build.gradle.kts`, `settings.gradle.kts`, `gradle/libs.versions.toml`), **AGP `9.2.1`**, **KSP `2.3.6`**, **Nodemon `3.1.4`**.

---

## 8. Application Preview

### Interface overview

The Android application organizes learning into five primary areas accessible via `BottomNavigation.kt`:
1. **Dashboard (`HomeScreen`, `WelcomeScreen`)**: Daily goals, XP progress, and quick-start algorithms.
2. **Algorithms (`AlgorithmSelectionScreen`, `AlgorithmDetailsScreen`)**: Browse sorting, searching, and graph algorithms.
3. **Visualizer (`ARVisualizerScreen`, `CodeTracerScreen`, `FormulaOverlayScreen`, `AlgorithmComparisonScreen`, `CodeSandboxScreen`, `DiagnosticsScreen`)**: Interactive 3D AR and 2D code/complexity views.
4. **Quiz (`QuizArenaScreen`, `QuizFeedbackScreen`, `QuizResultsScreen`)**: Timed/scored assessments with instant feedback.
5. **Leaderboard & Profile (`LeaderboardScreen`, `UserStatsScreen`, `AchievementsScreen`, `TrophyRoomScreen`, `ProfileDomainsScreen`)**: Rankings, badges, and account settings.

### Non-visual project preview

**Backend Health Check (`GET /api/health`):**

```json
{
  "status": "ok",
  "message": "Argovisum server running"
}
```

---

## 9. Getting Started

### Prerequisites

| Requirement | Minimum version | Purpose |
|---|---|---|
| Android Studio / JDK | JDK 11+ | Build and run `:app` and `:shared` |
| Android SDK | `minSdk 25`, `compileSdk 37` | Target Android runtime |
| Node.js & npm | Node 18+ (recommended) | Run `server/` REST API |
| MongoDB | Local or Atlas URI | Backend database |

### Clone the repository

```bash
git clone https://github.com/TheOrionGD/Argovisum.git
cd Argovisum
```

### Install dependencies

**Backend (`server/`):**

```bash
cd server
npm install
```

**Android (`:app` & `:shared`):**
Open the root project in Android Studio and sync Gradle, or run `./gradlew` from the root directory.

### Environment configuration

Create a local `.env` file in `server/` using `.env.example` as a reference:

```bash
cp .env.example server/.env
```

> **Note:** `server/server.js` currently calls `require('dotenv').config({ path: './Android' })`. Update that line to `require('dotenv').config()` (or `path: './.env'`) locally, or inject the environment variables directly.

Configure the required variables:

```env
PORT=5000
MONGODB_URI=mongodb+srv://<username>:<password>@<cluster>.mongodb.net/
MONGODB_NAME=argovisum
JWT_SECRET=replace_with_a_strong_random_secret
```

| Variable | Required | Purpose |
|---|---|---|
| `PORT` | No (default `5000`) | HTTP port for the Express server |
| `MONGODB_URI` | Yes | MongoDB connection string |
| `MONGODB_NAME` | Yes | Target MongoDB database name |
| `JWT_SECRET` | Yes | Secret key for signing/verifying 30-day JWTs |

### Database setup

Seed initial algorithms and quizzes into MongoDB:

```bash
cd server
npm run seed
```

### Start the development environment

**Start the backend server:**

```bash
cd server
npm run dev
```

**Run the Android app:**
Select the `app` run configuration in Android Studio and deploy to an ARCore-supported device or emulator (default `BASE_URL` is `http://10.0.2.2:5000/`, configurable via `BACKEND_BASE_URL` in `local.properties`).

### Build the application

```bash
./gradlew assembleDebug
```

### Run tests

```bash
./gradlew test
```

### Verify installation

Send a request to `http://localhost:5000/api/health` and verify it returns `{"status":"ok","message":"Argovisum server running"}`.

### Troubleshooting

| Problem | Possible cause | Resolution |
|---|---|---|
| `MONGODB_URI` undefined on server start | `server.js` points `dotenv` to `./Android` | Update `dotenv.config()` path to `.env` in `server/server.js` |
| Android app cannot reach local server | Emulator/device network mismatch | Set `BACKEND_BASE_URL` in `local.properties` |
| AR scene fails to initialize | Device lacks ARCore support | Test on an ARCore-compatible physical device |

---

## 10. How to Use

### Initial access

Launch the Argovisum Android app. `SplashScreen` checks `TokenManager` for an existing JWT; new users are routed to `OnboardingScreen` and `RegistrationScreen` / `LoginScreen`.

### Authentication workflow

1. Register with username, email, and password (`POST /api/auth/register`) or log in (`POST /api/auth/login`).
2. Complete onboarding by selecting `enrolledDomains` and `dailyGoalMinutes` (`PUT /api/user/onboarding`).

### Main application workflow

1. Select an algorithm category and algorithm from `AlgorithmSelectionScreen`.
2. Inspect `AlgorithmDetailsScreen` and launch **AR Visualizer**, **Code Tracer**, **Formula Overlay**, **Comparison**, or **Code Sandbox**.
3. Complete the corresponding quiz in `QuizArenaScreen`.
4. Review XP gained and unlocked badges in `QuizResultsScreen` and `TrophyRoomScreen`.
5. End the study session via `SessionSummaryScreen` and `FarewellScreen`.

### Common usage scenarios

**Scenario 1 — Offline Study & Sync**
Study algorithms and record sessions while offline; `SessionEntity` stores the session in Room, and `SessionSyncWorker` automatically syncs it to `POST /api/user/sessions` when connectivity returns.

**Scenario 2 — Earning Tiered Badges**
Score 100% accuracy on an algorithm quiz to unlock Bronze, Silver, or Gold badges persisted in both MongoDB (`Badge`) and Room (`BadgeEntity`).

### Ending a session

Users can review their session summary on `SessionSummaryScreen`, exit via `ExitConfirmationDialog`, or log out from the Profile section.

---

## 11. Project Highlights

### Engineering highlights

- **Clean Architecture + Hilt DI**: Strict separation of `domain/`, `data/`, and `presentation/` layers with Hilt bindings (`RepositoryModule.kt`, `NetworkModule.kt`, `DatabaseModule.kt`).
- **Offline-First Sync**: Room (`AppDatabase.kt`) paired with WorkManager (`SessionSyncWorker.kt`) ensures zero data loss offline.
- **Mixed Reality Integration**: Native `SceneView` AR (`2.2.1`) integrated directly into Jetpack Compose (`ARVisualizerScreen.kt`).

### Important implementation decisions

| Decision | Reason | Technical impact |
|---|---|---|
| Room + WorkManager | Support offline study on mobile | Requires `SessionEntity` sync state management |
| Hilt Dependency Injection | Decouple repositories and ViewModels | Enables swapping `Mock*Repository` and `*RepositoryImpl` |
| Express + Mongoose | Rapid REST API & flexible document schemas | Lightweight deployment with JWT auth |

### Implementation status summary

| Area | Status | Notes |
|---|---|---|
| Android Client (`:app`) | Implemented | Full UI, AR, Room, WorkManager, Retrofit |
| Shared KMP (`:shared`) | Scaffolded | `Platform.kt` for Android & iOS |
| Backend API (`server/`) | Implemented | Auth, Algorithms, Quizzes, User, Leaderboard |
| Landing Page (`landing-page/`) | Implemented | Static HTML/CSS/JS showcase |

---

## 12. Technical Overview

### Project structure

```text
Argovisum/
├── app/                          # Android Jetpack Compose + ARCore client
│   └── src/main/java/com/idianfuture/argovisum/
│       ├── data/                 # Room DB, Retrofit APIs, Repositories, SyncWorker
│       ├── di/                   # Hilt modules (Database, Network, Repository)
│       ├── domain/               # Models, Repository interfaces, UseCases
│       ├── presentation/         # Compose screens & ViewModels
│       └── ui/theme/             # Material 3 theme
├── shared/                       # Kotlin Multiplatform shared module
├── server/                       # Node.js + Express + MongoDB REST API
│   ├── middleware/               # JWT authentication middleware
│   ├── models/                   # Mongoose schemas
│   ├── routes/                   # Express API routes
│   ├── server.js                 # Server entry point
│   └── seed.js                   # Database seeder
├── landing-page/                 # Static HTML/CSS/JS conceptual landing page
├── gradle/                       # Gradle wrapper & libs.versions.toml
├── .env.example                  # Backend environment variable template
├── LICENSE                       # MIT License
└── README.md
```

### Module responsibilities

| Module | Responsibility | Main implementation |
|---|---|---|
| `:app` | Android UI, AR rendering, local DB, sync | `app/src/main/java/com/idianfuture/argovisum/` |
| `:shared` | Cross-platform KMP abstractions | `shared/src/commonMain/kotlin/com/idianfuture/shared/` |
| `server/` | REST API, JWT auth, MongoDB persistence | `server/server.js`, `server/routes/` |
| `landing-page/` | Static web showcase | `landing-page/index.html` |

---

## 13. Security and Reliability

### Authentication & Authorization

- Passwords are hashed using `bcryptjs` (10 salt rounds).
- Protected backend routes require `Authorization: Bearer <token>` verified by `server/middleware/auth.js` using 30-day JWTs.

### Secret management

- Secrets (`MONGODB_URI`, `JWT_SECRET`) are loaded via environment variables (`.env.example` provided; `.env` is gitignored).

### Known limitations

- `GET /api/auth/google` and `GET /api/auth/github` are skeleton endpoints.
- `server/server.js` references `./Android` in `dotenv.config({ path: './Android' })`, which must be updated to `.env` for local runs.

---

## 14. Testing and Deployment

### Testing strategy

Template unit and instrumented tests exist in `:app` and `:shared`, alongside `server/test-db.js` for MongoDB connectivity checks.

### Execute tests

```bash
./gradlew test
```

### Build verification

```bash
./gradlew assembleDebug
```

### Operational verification

Verify the backend is running via `GET /api/health`, which returns HTTP 200 with `{"status":"ok","message":"Argovisum server running"}`.

---

## 15. Future Improvements

### Planned technical improvements

1. **Complete OAuth 2.0 Integration:** Replace placeholder `YOUR_CLIENT_ID` URLs in `server/routes/auth.js` with production Google and GitHub OAuth flows.
2. **Filtered Leaderboard Queries:** Implement `timeRange` and `domain` filtering in `GET /api/leaderboard` and `FilterBottomSheet.kt`.
3. **Automated Test Suite:** Expand unit tests for `AlgorithmEngine`, ViewModels, and Express API endpoints, and add CI/CD workflows.
4. **Fix `dotenv` Path:** Update `server/server.js` to load `.env` directly.

---

## 16. Skills Demonstrated

### Technical skills

| Skill | Application in this project | Evidence |
|---|---|---|
| Android & Jetpack Compose | Declarative Material 3 UI & Navigation | `presentation/` screens |
| Augmented Reality (ARCore) | 3D algorithm visualization | `ARVisualizerScreen.kt`, `ArAssetLoader.kt` |
| Clean Architecture & Hilt | Modular DI, UseCases, Repositories | `di/`, `domain/`, `data/` |
| Offline-First Sync | Room + WorkManager background sync | `AppDatabase.kt`, `SessionSyncWorker.kt` |
| Backend REST API | Express + Mongoose + JWT Auth | `server/routes/`, `server/models/` |

---

## 17. Author Profile

### Project author

**TheOrionGD (Godfrey T. R.) & Team IDIAN FUTURE / Team XRADIAN FUTURE**

Lead technical architecture, Android/KMP client engineering, and backend REST API development for Argovisum.

### Profiles

- GitHub: [https://github.com/TheOrionGD](https://github.com/TheOrionGD)
- LinkedIn: [https://www.linkedin.com/in/theoriongd/](https://www.linkedin.com/in/theoriongd/)

### Project contribution

XR Innovation Centre faculty
Dr. S. Saravanan – Faculty Head & Executive Director
Dr. R. Jaiganesh – Technical Coordinator
Mrs. R. Jasmine – XR Research Advisor

XR Club Executive Committee
K. Nandhini – President
Godfrey T. R. – Vice President
A. Rexcia – General Secretary
R. Manasa Shree – Treasurer

Team XRADIAN FUTURE
Technical Architecture & Engineering – Godfrey
Product Strategy & Management – Nandini
Application Development – Grish
User Experience & Spatial Interaction Design – Rexcia
3D Modelling & AR Visualization – Sachin
Software Testing & Quality Assurance – Manasha

---

## 18. License and Acknowledgements

### License

This project is distributed under the **MIT License**.

See the [LICENSE](LICENSE) file for complete licensing terms.

### Third-party acknowledgements

| Resource | Purpose | Attribution or license |
|---|---|---|
| Jetpack Compose & AndroidX | Android UI, Room, WorkManager, Hilt | Apache 2.0 |
| SceneView (`arsceneview`) | ARCore 3D rendering on Android | Apache 2.0 |
| Express.js & Mongoose | Node.js REST API & MongoDB ODM | MIT |
| Retrofit & OkHttp | Android HTTP networking | Apache 2.0 |

### Final note

Argovisum is an actively developed Mixed Reality computer science learning platform combining Android AR, offline-first persistence, and a Node.js/MongoDB backend.

### Documentation index

- [PRD.md](PRD.md) — Product Requirements Document
- [DESIGN.md](DESIGN.md) — UI/UX Design Documentation
- [TECH_STACK.md](TECH_STACK.md) — Technology Stack Documentation
- [TASK.md](TASK.md) — Development Task Tracking
- [ARCHITECTURE.md](ARCHITECTURE.md) — System Architecture
- [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md) — Database Documentation
- [API_DOCUMENTATION.md](API_DOCUMENTATION.md) — API Reference
- [USER_FLOW.md](USER_FLOW.md) — User Journey Documentation
- [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) — Feature Acceptance Requirements
- [.env.example](.env.example) — Environment Variable Template
- [LICENSE](LICENSE) — MIT License
- [CHANGELOG.md](CHANGELOG.md) — Project Change History
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) — Community Conduct Guidelines
- [CONTRIBUTING.md](CONTRIBUTING.md) — Contribution Guidelines
- [SECURITY.md](SECURITY.md) — Security Policy

---

<p align="center">
  <sub>Powered by Kotlin, Jetpack Compose, SceneView AR, Node.js & MongoDB · Developed and maintained by <a href="https://github.com/TheOrionGD">TheOrionGD</a></sub>
</p>

<p align="center">
  <sub>Part of TheOrionGD Product Line · Argovisum</sub>
</p>
