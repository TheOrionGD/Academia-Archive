# Product Requirements Document

## Product overview

Scholmsai is a college course-end semester project and a role-based learning management web application for students, instructors, and administrators. The frontend is React 19 with Vite and TypeScript. The backend is an Express 5 REST API backed by MongoDB through Mongoose. The application can operate offline through browser `localStorage`.

Related: [README](README.md) | [Architecture](ARCHITECTURE.md) | [API Reference](API_DOCUMENTATION.md) | [User Flows](USER_FLOW.md)

## Problem statement

Learners need course discovery, lesson delivery, assessment, progress visibility, and communication in one interface. They may also benefit from AI-generated explanations adapted to learning preferences. Instructors need course and chat workflows, while administrators need user, course, and engagement views.

## Objectives

1. Provide role-specific dashboards.
2. Persist course, user, progress, and chat data when MongoDB is available.
3. Preserve a usable offline fallback when the backend is unavailable.
4. Integrate optional Gemini text, structured JSON, speech, and live voice capabilities.
5. Present progress, leaderboard, learning insights, and certificates.

## Target users

| Persona | Goals | Current implementation |
|---|---|---|
| Student | Browse courses, enroll, complete lessons, take quizzes, chat | Implemented in `StudentDashboard` |
| Instructor | Manage assigned courses and student chats | Implemented in `InstructorDashboard` |
| Administrator | Manage users and courses, view analytics | Implemented in `AdminDashboard` |

## Functional requirements

| ID | Requirement | Status |
|---|---|---|
| FR-01 | Seeded demo users and courses | Implemented |
| FR-02 | Frontend login and registration | Implemented as demo local login |
| FR-03 | Role-based dashboard rendering | Implemented |
| FR-04 | Student enrollment | Implemented |
| FR-05 | Course lesson completion and bookmarks | Implemented |
| FR-06 | Quiz generation and score storage | Implemented, requires Gemini key |
| FR-07 | Course and profile chat sessions | Implemented |
| FR-08 | Instructor course creation | Implemented |
| FR-09 | Administrator user/course management | Implemented |
| FR-10 | MongoDB persistence | Implemented, optional |
| FR-11 | Browser `localStorage` fallback | Implemented |
| FR-12 | Gemini recommendations and insights | Implemented, key-dependent |
| FR-13 | Live voice tutor | Implemented, key/browser-microphone-dependent |
| FR-14 | Printable certificate | Implemented |

## Non-functional requirements

- The frontend development server is configured for port 3000.
- The API server defaults to port 5000.
- API requests have a 3-second browser timeout.
- MongoDB connection attempts have 5-second Atlas and 3-second local limits.
- CORS is open to all origins.
- The UI supports light/dark class state and utility-based responsive layouts.
- There is no automated test suite or CI configuration in the repository.

## User stories

1. As a student, I can enroll in a course and view lesson progress.
2. As a student, I can complete lessons, set learning preferences, and take quizzes.
3. As a student, I can chat with course instructors and receive AI assistance.
4. As an instructor, I can create courses and view chats for assigned courses.
5. As an administrator, I can manage users, roles, courses, and analytics.
6. As a user, I can continue in offline mode when the API is unavailable.

## Scope and limitations

**Included:** Role dashboards, seeded data, CRUD APIs, progress, chat, Gemini text/JSON/audio/live integrations, MongoDB and local fallback.

**Partially implemented:** Authentication, authorization, instructor query handling, responsive validation.

**Not implemented:** Password hashing, server-issued sessions, automated tests, CI/CD, Docker, production frontend hosting, and server-side AI proxying.

## Dependencies and constraints

- Node.js and npm are required for local development.
- MongoDB is optional.
- Gemini API access is required for AI features.
- The frontend API URL is fixed to `http://127.0.0.1:5000/api`.
- Browser microphone permission is required for live voice tutoring.

## Success criteria

1. A frontend build succeeds through `npm run build`.
2. A logged-in student can view or enroll in a course.
3. Progress, quizzes, and chats update React state and persist through the API or local storage.
4. The Express health endpoint reports a result.
5. AI features fail gracefully when no key or service is available.

## Implementation status

| Status | Meaning |
|---|---|
| Implemented | Present in source and no simulated/proxy-only implementation is known |
| Partially implemented | UI/API exists but security, validation, or integration is incomplete |
| Unverified | Source exists, but no automated runtime verification is available |
| Planned | Identified improvement, not represented in source |
