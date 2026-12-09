# Product Requirements Document (PRD) — Argovisum

## 1. Product Overview

**Argovisum** is a Mixed Reality (AR) algorithm visualizer and gamified computer science learning platform developed by **Team IDIAN FUTURE**. It combines an Android Jetpack Compose + ARCore/SceneView client, a Kotlin Multiplatform (`:shared`) module, a Node.js/Express + MongoDB REST API (`server/`), and a static conceptual landing page (`landing-page/`).

## 2. Problem Statement

Computer science students and self-taught developers often struggle to build mental models of abstract algorithms (sorting, searching, graph traversal) from static 2D diagrams. Without interactive step-by-step code tracing and spatial visualization, connecting source code to memory state and Big-O complexity remains challenging.

## 3. Target Audience

- **CS Students**: Learning Data Structures & Algorithms (DSA) in academic or self-study settings.
- **Educators & Tutors**: Demonstrating algorithm behavior in 3D space.
- **Interview Candidates**: Practicing algorithmic concepts and testing knowledge via quizzes.

## 4. Product Objectives

1. Project interactive 3D algorithm representations into physical space using ARCore/SceneView.
2. Provide synchronized code tracing, formula overlays, algorithm comparisons, and a code sandbox.
3. Support offline-first study with Room local persistence and WorkManager background sync.
4. Motivate learners through XP, levels, daily study-minute goals, tiered badges, and a global leaderboard.

## 5. Functional Requirements

### Implemented
- **FR-01 User Authentication**: Register (`POST /api/auth/register`) and login (`POST /api/auth/login`) with email/username and bcrypt-hashed passwords, returning a 30-day JWT.
- **FR-02 Onboarding**: Save `enrolledDomains` and `dailyGoalMinutes` (`PUT /api/user/onboarding`).
- **FR-03 Algorithm Catalog**: Fetch all algorithms (`GET /api/algorithms`) and single algorithm details (`GET /api/algorithms/:id`).
- **FR-04 AR Visualization**: Render 3D algorithm assets (`3d_assets.json`) in `ARVisualizerScreen.kt` via SceneView.
- **FR-05 Code Tracing & Comparison**: Step through algorithm execution (`CodeTracerScreen.kt`), compare complexities (`AlgorithmComparisonScreen.kt`), view formulas (`FormulaOverlayScreen.kt`), and experiment in `CodeSandboxScreen.kt`.
- **FR-06 Quizzes & Gamification**: Fetch quiz questions (`GET /api/quizzes/:algorithmId`), submit scores (`POST /api/quizzes/submit`), award XP, and unlock Bronze/Silver/Gold badges on 100% accuracy.
- **FR-07 Study Sessions & Sync**: Record sessions locally in Room (`SessionEntity`) and sync to `POST /api/user/sessions` via `SessionSyncWorker.kt`.
- **FR-08 Leaderboard**: View top 50 users ranked by `totalXp` (`GET /api/leaderboard`).

### Partially Implemented / Proposed
- **FR-09 OAuth 2.0 Login**: `GET /api/auth/google` and `GET /api/auth/github` currently return skeleton placeholder URLs (`YOUR_CLIENT_ID`).
- **FR-10 Filtered Leaderboard**: `timeRange` and `domain` query parameters on `GET /api/leaderboard` are planned but not yet implemented.

## 6. Non-Functional Requirements

- **Offline Resilience**: Room (`AppDatabase`) caches user, badge, and session data locally.
- **Platform Support**: Android `minSdk = 25`, `targetSdk = 37`, Java 11.
- **Security**: Passwords hashed with `bcryptjs` (10 salt rounds); protected routes require `Authorization: Bearer <token>`.

## 7. Known Limitations

- `server/server.js` loads `dotenv` from `./Android` (a deleted file), requiring manual `.env` path adjustment or environment injection.
- Automated test coverage is minimal (template unit/instrumented tests and `server/test-db.js`).
