# API Documentation — Argovisum

- **Base URL**: `http://localhost:5000` (local) / `http://10.0.2.2:5000/` (Android Emulator default in `app/build.gradle.kts`).
- **Authentication**: JWT Bearer token (`Authorization: Bearer <token>`) verified by `server/middleware/auth.js`.

## 1. Health Check

- **`GET /api/health`** (Public)
  - **200 OK**: `{ "status": "ok", "message": "Argovisum server running" }`

## 2. Authentication (`/api/auth`)

- **`POST /api/auth/register`** (Public)
  - **Body**: `{ "username": String, "email": String, "passwordHash": String }`
  - **201 Created**: `{ "token": String, "user": { _id, username, email, totalXp, studyTimeMinutes, level, enrolledDomains } }`
  - **400 Bad Request**: `{ "error": "User already exists" }`
- **`POST /api/auth/login`** (Public)
  - **Body**: `{ "email": String, "passwordHash": String }`
  - **200 OK**: `{ "token": String, "user": { ... } }`
  - **400 Bad Request**: `{ "error": "Invalid credentials" }`
- **`GET /api/auth/google`** & **`GET /api/auth/github`** (Public, Skeleton)
  - **200 OK**: `{ "message": "...", "oauthUrl": "...client_id=YOUR_CLIENT_ID" }`

## 3. Algorithms (`/api/algorithms`)

- **`GET /api/algorithms`** (Public) — Returns array of `Algorithm` documents.
- **`GET /api/algorithms/:id`** (Public) — Returns single `Algorithm` or `404 { "error": "Algorithm not found" }`.

## 4. Quizzes (`/api/quizzes`)

- **`GET /api/quizzes/:algorithmId`** (Public) — Returns array of `Quiz` questions for `algorithmId`.
- **`POST /api/quizzes/submit`** (Protected — JWT)
  - **Body**: `{ "algorithmId": String, "score": Number, "totalQuestions": Number }`
  - **200 OK**: `{ "success": true, "xpAwarded": Number, "earnedBadge": Badge | null }` (Awards badge if `percentage === 100`).

## 5. User (`/api/user`) — All Protected (JWT)

- **`GET /api/user/profile`** — Returns user profile without `passwordHash` (`404` if not found).
- **`GET /api/user/badges`** — Returns all badges with `earnedDate` (ISO string if earned, `null` otherwise).
- **`GET /api/user/sessions`** — Returns user's `Session` records sorted by `createdAt` descending.
- **`POST /api/user/sessions`** — Creates a `Session` and increments `User.studyTimeMinutes` and `User.totalXp`. Returns `201 { "success": true }`.
- **`PUT /api/user/onboarding`** — Updates `enrolledDomains` and `dailyGoalMinutes`. Returns `200 { "success": true }`.

## 6. Leaderboard (`/api/leaderboard`)

- **`GET /api/leaderboard`** (Public)
  - **Query Params (documented in comments, not yet filtered)**: `timeRange`, `domain`.
  - **200 OK**: Top 50 users sorted by `totalXp` descending: `[{ _id, username, xp, badgesCount, studyTimeMinutes }]`.
