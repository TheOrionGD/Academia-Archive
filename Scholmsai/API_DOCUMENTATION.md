# API Documentation

## Overview

The backend is an Express 5 API. The frontend uses:

```text
http://127.0.0.1:5000/api
```

The server listens on `PORT` or `5000` and on `0.0.0.0`.

Related: [Architecture](ARCHITECTURE.md) | [Database Schema](DATABASE_SCHEMA.md) | [Security](SECURITY.md)

## Authentication and authorization

No authentication token or authorization middleware is implemented. API routes are not protected.

## Headers

`Content-Type: application/json` is used for JSON POST and PUT requests. CORS is configured to accept all origins for `GET`, `POST`, `PUT`, and `DELETE`.

## Base server routes

### GET /

**Response**

```json
{
  "status": "Connected",
  "message": "Smart LMS API Server is active.",
  "db_connected": true
}
```

The status is `"Running (Waiting for DB)"` when Mongoose is not connected.

### GET /api/health

**Success**

```json
{
  "status": "ok",
  "database": "connected",
  "timestamp": "2026-01-01T00:00:00.000Z"
}
```

`database` is `"disconnected"` when Mongoose is not connected.

## Initialization

### GET /api/init

Returns four collections when connected.

```json
{
  "users": [],
  "courses": [],
  "progress": [],
  "chats": [],
  "db_pending": false
}
```

If MongoDB is not connected:

```json
{
  "users": [],
  "courses": [],
  "progress": [],
  "chats": [],
  "db_pending": true
}
```

## Seed

### POST /api/seed

Deletes all existing `User`, `Course`, and `Progress` documents, then inserts supplied arrays.

**Request body**

```json
{
  "users": [],
  "courses": [],
  "progress": []
}
```

**Success**

```json
{
  "success": true,
  "message": "Seeding complete."
}
```

**Errors:** `400` when MongoDB is unavailable or seeding fails.

## Users

| Method | Path | Operation |
|---|---|---|
| GET | `/api/users` | List users |
| POST | `/api/users` | Create user |
| PUT | `/api/users/:id` | Update by numeric `id` |
| DELETE | `/api/users/:id` | Delete by numeric `id` |

The request body follows the [User schema](DATABASE_SCHEMA.md).

**POST success:** The created Mongoose document.

**PUT success:** The updated Mongoose document or `null` if no match.

**DELETE success:**

```json
{ "success": true }
```

**Error:** `400` with `{ "error": "message" }` for handled POST, PUT, and DELETE operations.

## Courses

| Method | Path | Operation |
|---|---|---|
| GET | `/api/courses` | List courses |
| POST | `/api/courses` | Create course |
| PUT | `/api/courses/:id` | Update by numeric `id` |
| DELETE | `/api/courses/:id` | Delete by numeric `id` |

Course fields are defined in [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md).

**DELETE success:** `{ "success": true }`.

## Progress

### GET /api/progress

Returns all progress documents.

### POST /api/progress

Upserts by `userId` and `courseId`.

**Request body**

```json
{
  "userId": 10001,
  "courseId": 20001,
  "completedLessons": [1, 2],
  "quizScores": { "1": 100 },
  "timeSpent": { "1": 300 },
  "bookmarkedLessonIds": [2]
}
```

**Success:** The updated or created progress document.

**Error:** `400` with `{ "error": "message" }`.

## Chats

### GET /api/chats

Returns all chat sessions.

### POST /api/chats

Upserts by `id`.

**Request body**

```json
{
  "id": "session-example",
  "courseId": 20001,
  "studentId": 10001,
  "messages": [
    {
      "id": "message-example",
      "senderId": 10001,
      "senderName": "Example Student",
      "content": "Question",
      "timestamp": "2026-01-01T00:00:00.000Z",
      "role": "Student"
    }
  ],
  "lastMessageAt": "2026-01-01T00:00:00.000Z"
}
```

**Success:** The updated or created chat session.

**Error:** `400` with `{ "error": "message" }`.

## HTTP status codes

| Status | Use |
|---|---|
| 200 | Health and successful reads/writes |
| 400 | Handled create/update/delete/seed/progress/chat errors |
| 500 | `/api/init` database query failure |

## Validation and rate limiting

Mongoose uniqueness and required fields are limited as documented in [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md). The frontend performs some form checks. No API schema validation middleware or rate limiting is implemented.

## External integrations

Google Gemini calls are made from frontend services, not from an Express route. They are not API endpoints in this repository.
