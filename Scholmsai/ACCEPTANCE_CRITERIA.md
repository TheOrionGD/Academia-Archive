# Acceptance Criteria

## AC-01 Application startup

**Preconditions:** Dependencies are installed.

- Running `npm run dev` starts Vite on port 3000.
- Running `node server/server.js` starts the Express server on port 5000.
- The health endpoint returns HTTP 200.

**Negative:** If MongoDB is unavailable, the server remains running and reports disconnected.

**Verification status:** Build script source-verified; runtime not automatically verified.

## AC-02 Landing and login

**Preconditions:** User data is loaded from the API or seeded local data.

- Valid demo credentials authenticate in the frontend.
- The numeric user ID is stored in `smart_lms_current_user_id`.
- Invalid credentials show `Identity not verified. Check credentials.`.
- Reload restores the matching user when that ID exists.

**Role checks:** The role enum controls the dashboard component rendered.

**Verification status:** Implemented, unverified by automated test.

## AC-03 Registration

- A valid name, username, and password creates a Student.
- Duplicate usernames are rejected.
- Enrollment is initialized to an empty array.
- The account uses the API or local-storage fallback.

**Verification status:** Implemented, unverified.

## AC-04 Student enrollment

- Available course enrollment adds the course ID to `enrolledCourseIds`.
- The course moves out of available-course results.
- Updated user state is persisted.

**Negative:** Enrolling twice must not add a duplicate ID.

**Verification status:** Implemented.

## AC-05 Lessons and bookmarks

- A lesson toggle adds or removes its ID from `completedLessons`.
- A bookmark toggle adds or removes it from `bookmarkedLessonIds`.
- Progress creates a record if none exists.
- Progress is persisted through the API or local storage.

**Edge cases:** Missing `bookmarkedLessonIds` is treated as empty.

**Verification status:** Implemented.

## AC-06 Quiz generation

**Preconditions:** `GEMINI_API_KEY` is available to Vite.

- Gemini receives lesson content and optional preferences.
- Structured output is parsed into quiz questions.
- A quiz has 3 questions and 4 options as requested by the prompt.

**Negative:** API failure logs and returns a feature error rather than fake quiz data.

**Verification status:** Implemented, external service unverified.

## AC-07 Adaptive lesson content

- The learner preference fields are passed to the adaptation prompt.
- Gemini output or a handled error is shown.

**Verification status:** Implemented, external service unverified.

## AC-08 Course CRUD

- Admin/instructor course forms can create or edit a course.
- Delete confirmation is required in the administrator UI.
- Delete removes the course from React state.
- Student enrollment IDs are filtered when a course is deleted.
- API or local-storage fallback persists the operation.

**Permission check:** No server authorization is enforced.

**Verification status:** Partially implemented; API unprotected.

## AC-09 Chat sessions

- Sending a message creates or extends a chat session.
- The message contains sender ID, name, content, timestamp, and role.
- `lastMessageAt` is updated.
- The session uses API or local-storage persistence.

**Edge case:** Instructor-admin chat uses course ID `0`.

**Verification status:** Implemented.

## AC-10 Administrator analytics

- Analytics show totals derived from loaded users, courses, and progress.
- Recharts renders available role, course, and interaction data.
- A missing engagement cohort is reported with a 0 value where calculated.

**Verification status:** Implemented.

## AC-11 Live voice tutor

**Preconditions:** Browser microphone permission and Gemini key are available.

- Microphone PCM is streamed to Gemini Live.
- Returned audio is decoded and played.
- Stop closes the live session and releases audio resources.

**Negative:** Permission denial or connection failure opens an error state or log.

**Verification status:** Implemented, runtime unverified.

## AC-12 Offline fallback

- If `/api/init` times out or fails, initial data is loaded from `localStorage`.
- CRUD operations fall back to matching local arrays.
- The server status is presented as offline.

**Verification status:** Implemented.

## AC-13 Build

- `npm run build` invokes Vite.
- No placeholder template or broken local asset reference is required for build success.

**Verification status:** Script source-verified; latest build runtime permission was not completed.
