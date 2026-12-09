# User Flow Documentation

## Roles

| Role | Source | Main dashboard |
|---|---|---|
| Student | `Role.Student` | [StudentDashboard](components/StudentDashboard.tsx) |
| Instructor | `Role.Instructor` | [InstructorDashboard](components/InstructorDashboard.tsx) |
| Administrator | `Role.Admin` | [AdminDashboard](components/AdminDashboard.tsx) |

Related: [PRD](PRD.md) | [Acceptance Criteria](ACCEPTANCE_CRITERIA.md) | [Design](DESIGN.md)

## Start flow

```mermaid
flowchart TD
    A["Open Vite application"] --> B["Landing page"]
    B --> C["Get Started"]
    C --> D["Login or register"]
    D --> E{"Credentials valid?"}
    E -->|Yes| F["Store numeric user ID in localStorage"]
    F --> G["Render role dashboard"]
    E -->|No| H["Show identity error"]
```

## Registration

1. Select registration.
2. Enter full name, username, and password.
3. The frontend creates a Student role.
4. The app rejects duplicate usernames.
5. The account is persisted through the API or local storage.

Registration is demo/local and has no email verification or password recovery.

## Login

1. Enter username and password.
2. The frontend searches seeded or loaded users.
3. On success, `smart_lms_current_user_id` is saved.
4. The matching role dashboard is rendered.
5. On reload, the numeric ID restores the session.

## Student flow

```mermaid
flowchart LR
    A["Student dashboard"] --> B["Explore courses"]
    B --> C["Enroll"]
    C --> D["Open course"]
    D --> E["Read or complete lessons"]
    E --> F["Take quiz"]
    F --> G["Save quiz score"]
    E --> H["Bookmark lesson"]
    D --> I["Chat with instructor"]
    D --> J["Set learning preferences"]
```

### Student learning

1. Search available courses or view enrolled courses.
2. Enroll through the course card action.
3. Open a course detail view.
4. Complete or bookmark lessons.
5. Generate quizzes and receive Gemini feedback when configured.
6. View progress and potential certificate status.

### Student AI preferences

The preference dialog stores learning level, style, tone, and pace. The values are passed to lesson rewriting and quiz generation where that integration is called.

## Instructor flow

```mermaid
flowchart TD
    A["Instructor dashboard"] --> B["My courses"]
    A --> C["Student messages"]
    B --> D["Create course"]
    B --> E["Open course details"]
    C --> F["Select conversation"]
    F --> G["Send message"]
    A --> H["Contact Admin"]
```

## Administrator flow

1. Open analytics, users, courses, or messages.
2. Add or edit users.
3. Change user roles.
4. Delete users or courses after browser confirmation.
5. View Recharts dashboards.
6. Generate an optional Gemini system report.
7. Use course ID `0` system chats.

## Chat flow

```mermaid
sequenceDiagram
    participant S as Student
    participant C as ChatWindow
    participant A as App
    participant P as dataService

    S->>C: Enter message
    C->>A: onSendMessage
    A->>A: Create ChatMessage
    A->>P: saveChatSession
    P-->>C: API or localStorage result
```

## Error paths

- Invalid login: identity error remains on screen.
- Duplicate registration: duplicate username message.
- Backend unavailable: API operations fall back to `localStorage`.
- Gemini unavailable: feature-specific fallback or error message.
- Missing microphone permission: live voice connection cannot complete.
- Database unavailable: server remains active in no-DB mode.

## Logout

Logout sets the current user to `null`, clears `smart_lms_current_user_id`, and returns to the landing page.
