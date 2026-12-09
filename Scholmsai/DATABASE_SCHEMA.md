# Database Schema

## Technology

MongoDB is accessed through Mongoose 9.1.3. The server first tries `MONGODB_URI`, then `LOCAL_MONGODB_URI`, with a default of `mongodb://127.0.0.1:27017/smartlms`.

The frontend can also store a parallel copy in browser `localStorage` under:

- `smart_lms_users`
- `smart_lms_courses`
- `smart_lms_progress`
- `smart_lms_chats`
- `smart_lms_current_user_id`
- `smart_lms_theme`

Related: [API Reference](API_DOCUMENTATION.md) | [Architecture](ARCHITECTURE.md)

## Entities

### User

| Field | Type | Required in schema | Notes |
|---|---|---|---|
| `_id` | ObjectId | Mongoose generated | Internal MongoDB key |
| `id` | Number | Yes, unique | Frontend identifier |
| `name` | String | No | Display name |
| `displayName` | String | No | Optional display label |
| `username` | String | No | Demo login name |
| `password` | String | No | Plaintext demo field; not hashed |
| `role` | String | No | `Student`, `Instructor`, or `Admin` |
| `enrolledCourseIds` | Number[] | No | Course numeric IDs |
| `profilePicture` | String | No | Image URL |
| `coverPhoto` | String | No | Image URL |
| `bio` | String | No | Profile text |
| `contactEmail` | String | No | Profile email |
| `socialLinks.twitter` | String | No | Optional URL |
| `socialLinks.linkedin` | String | No | Optional URL |
| `socialLinks.github` | String | No | Optional URL |
| `socialLinks.website` | String | No | Optional URL |
| `preferences.learningLevel` | String | No | Beginner/Intermediate/Advanced |
| `preferences.learningStyle` | String | No | Visual/Analogy/Step-by-step/Scenario-based/Technical |
| `preferences.tonePreference` | String | No | Friendly/Formal/Concise/Detailed/Motivational |
| `preferences.pacePreference` | String | No | Slow/Normal/Fast |

### Course

| Field | Type | Required |
|---|---|---|
| `_id` | ObjectId | Mongoose generated |
| `id` | Number | Yes, unique |
| `title` | String | No |
| `description` | String | No |
| `instructorIds` | Number[] | No |
| `imageUrl` | String | No |
| `lessons` | Lesson[] | No |
| `reviews` | Review[] | No |

### Lesson

| Field | Type | Required |
|---|---|---|
| `id` | Number | No |
| `title` | String | No |
| `content` | String | No |
| `type` | String | No |

Lesson values are not restricted to an enum in Mongoose. Frontend types use `video`, `text`, or `quiz`.

### Review

| Field | Type |
|---|---|
| `studentId` | Number |
| `rating` | Number |
| `comment` | String |
| `createdAt` | String |

### Progress

| Field | Type | Required |
|---|---|---|
| `_id` | ObjectId | Mongoose generated |
| `userId` | Number | No |
| `courseId` | Number | No |
| `completedLessons` | Number[] | No |
| `quizScores` | Map<Number, Number> | No |
| `timeSpent` | Map<Number, Number> | No |
| `bookmarkedLessonIds` | Number[] | No |

The progress route uses an upsert by `{ userId, courseId }`, but this pair is not declared as a unique compound index.

### ChatSession

| Field | Type | Required |
|---|---|---|
| `_id` | ObjectId | Mongoose generated |
| `id` | String | Yes, unique |
| `courseId` | Number | No |
| `studentId` | Number | No |
| `messages` | ChatMessage[] | No |
| `lastMessageAt` | String | No |

### ChatMessage

| Field | Type |
|---|---|
| `id` | String |
| `senderId` | Number |
| `senderName` | String |
| `content` | String |
| `timestamp` | String |
| `role` | String |

## Relationships

- `User.enrolledCourseIds` references `Course.id`.
- `Course.instructorIds` references `User.id`.
- `Progress.userId` references `User.id`.
- `Progress.courseId` references `Course.id`.
- `ChatSession.studentId` references `User.id`.
- `ChatSession.courseId` references `Course.id`, or `0` for an instructor-admin system chat.
- `ChatMessage.senderId` references `User.id`.

These are application-level references; no MongoDB foreign key constraints exist.

## Indexes and constraints

- `User.id`: unique
- `Course.id`: unique
- `ChatSession.id`: unique
- No explicit indexes beyond Mongoose-generated `_id` and the declared unique fields

## Seeding

`POST /api/seed` deletes all `User`, `Course`, and `Progress` documents and inserts the request body. It does not delete or seed `ChatSession`.

The frontend posts `INITIAL_USERS`, `INITIAL_COURSES`, and `INITIAL_PROGRESS` when `/api/init` returns no users/courses and the database is connected.

## Safe example

```json
{
  "id": 10001,
  "name": "Example Student",
  "username": "example.student",
  "password": "demo-placeholder",
  "role": "Student",
  "enrolledCourseIds": [20001]
}
```

This is example data only. The source contains demo passwords that should not be reused as a security mechanism.
