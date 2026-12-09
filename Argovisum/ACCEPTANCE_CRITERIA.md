# Acceptance Criteria — Argovisum

## 1. Existing & Verified Behavior

### AC-01: User Registration & Login
- **Given** a new user submits `username`, `email`, and `passwordHash` to `POST /api/auth/register`
- **When** neither `email` nor `username` exists in MongoDB
- **Then** the server hashes the password with `bcryptjs`, saves the user, and returns `201` with a 30-day JWT and user profile.

### AC-02: Protected Route Authorization
- **Given** a client requests `/api/user/profile` without an `Authorization: Bearer <token>` header
- **When** `authMiddleware` executes
- **Then** the server responds with `401 { "error": "No token, authorization denied" }`.

### AC-03: Quiz Submission & Badge Award
- **Given** an authenticated user submits `score === totalQuestions` to `POST /api/quizzes/submit`
- **When** `percentage === 100`
- **Then** the server awards `1000` XP, increments `User.totalXp`, and attaches a matching `Badge` if not already earned.

## 2. Incomplete / Proposed Behavior

### AC-04: OAuth 2.0 Login (Incomplete)
- **Given** a user initiates Google or GitHub OAuth
- **When** `/api/auth/google` or `/api/auth/github` is called
- **Then** it should complete OAuth token exchange (currently returns skeleton `YOUR_CLIENT_ID` URL).

### AC-05: Filtered Leaderboard (Proposed)
- **Given** `timeRange` or `domain` query parameters on `GET /api/leaderboard`
- **When** queried
- **Then** results should filter by time window and domain (currently returns global all-time top 50).
