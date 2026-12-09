# Development Task Tracking

## Status legend

- **Completed:** Source implementation exists.
- **In progress:** Partially implemented or not robustly verified.
- **Pending:** Improvement without source implementation.
- **Blocked:** Requires external decision or service.

## Completed

| Task | Verification evidence |
|---|---|
| React role dashboards | `App.tsx`, dashboard components |
| Seeded demo users and courses | `initialData.ts` |
| Student enrollment and progress | `App.tsx`, `StudentDashboard.tsx` |
| Course CRUD API | `server/server.js` |
| MongoDB Mongoose models | `server/models.js` |
| Browser offline persistence | `services/dataService.ts` |
| Gemini recommendations, summaries, quizzes | `services/geminiService.ts` |
| Gemini live voice assistant | `services/liveService.ts`, `AIVoiceAssistant.tsx` |
| Administrator charts | `AdminDashboard.tsx` |
| Vite build script | `package.json` |
| MIT license | `LICENSE` |

## In progress

| Task | Issue | Next action |
|---|---|---|
| Authentication | Frontend plaintext demo credentials | Add hashing and server sessions |
| Authorization | React role views without API middleware | Protect and validate every mutation |
| Database seeding | Frontend-triggered seed operation | Verify startup and idempotency |
| Instructor query workflow | `onAskQuery={() => {}}` is an empty callback | Implement persistence/API contract |
| Responsive validation | Utility classes exist, no browser test | Add viewport tests/screenshots |
| AI integration | Direct browser SDK calls | Move API calls behind backend proxy |

## Pending

| Priority | Task | Severity |
|---|---|---|
| High | Add authentication and authorization | Critical |
| High | Add automated tests | Critical |
| High | Remove plaintext demo password fields | Critical |
| High | Restrict CORS | High |
| High | Add server-side request validation | High |
| Medium | Add CI/CD workflows | Medium |
| Medium | Parameterize API base URL | Medium |
| Medium | Add migration and seed scripts | Medium |
| Medium | Add pagination and search to large datasets | Medium |
| Low | Add centralized design tokens | Low |

## Known defects and risks

- The `onAskQuery` callback is empty in `App.tsx`.
- The login UI advertises controls that are not implemented in source.
- The API has no authentication middleware.
- The backend no-database mode is reachable while write routes may fail.
- The `fs`, `path`, and `url` package entries have Node built-in alternatives and may be unnecessary.
- No test command or test files are defined.

## Dependencies between tasks

```mermaid
flowchart LR
    A[Define auth model] --> B[Add sessions or JWT]
    B --> C[Protect Express routes]
    C --> D[Add role authorization]
    D --> E[Add integration tests]
    E --> F[Configure CI]
    G[Define API config] --> H[Environment-based frontend API URL]
    H --> E
```
