# Development Task Tracking - UNIMESHZK

Status definitions: **Done** (source exists and verification evidence exists), **Implemented/Unverified** (source exists but behavior or environment is not confirmed), **Partial**, **Pending**, and **Blocked**.

See [PRD](PRD.md), [Acceptance Criteria](ACCEPTANCE_CRITERIA.md), and [Test evidence in README](README.md).

| ID | Feature/task | Status | Evidence | Priority |
|---|---|---|---|---|
| T-01 | Mobile application structure | Implemented/Unverified | `Unimeshzk/src`, Jest tests | High |
| T-02 | React Navigation and bottom tabs | Implemented/Unverified | `AppNavigator.tsx` | High |
| T-03 | Fastify REST backend | Implemented/Unverified | `backend/src/app.ts` and route modules | High |
| T-04 | MongoDB/Mongoose models | Implemented/Unverified | `backend/src/models/index.ts` | High |
| T-05 | Prisma MongoDB schema | Configured/Unverified | `backend/prisma/schema.prisma` | High |
| T-06 | Device registration/challenge | Implemented/Unverified | Device routes/controllers/tests | High |
| T-07 | Episode create/read/cancel workflows | Implemented/Unverified | Episode routes/controllers | High |
| T-08 | SHARP spatial utilities | Implemented/Unverified | Backend/mobile SHARP utilities and tests | High |
| T-09 | Capsule issue/redeem/revoke | Implemented/Unverified | Capsule routes/controller/tests | High |
| T-10 | Outcome recording | Implemented/Unverified | Outcome route/controller | Medium |
| T-11 | Profile CRUD/upgrade | Implemented/Unverified | Profile routes/controller/tests | Medium |
| T-12 | Location ping and guardian registration | Implemented/Unverified | Location routes/models | High |
| T-13 | Signal-loss watchdog | Implemented/Unverified | `LocationWatchdogService` and test file | High |
| T-14 | Firebase Admin integration | Configured/Unverified | `config/firebase.ts`; credentials required | High |
| T-15 | Firebase/Google client auth | Configured/Unverified | Mobile dependencies/configuration | High |
| T-16 | Brevo/SMTP email OTP and alerts | Configured/Unverified | `authRoutes.ts`, watchdog service | Medium |
| T-17 | WebRTC ICE/TURN configuration | Partial/Unverified | `IceServerService`, route, call tests | High |
| T-18 | Socket.IO signaling | Implemented/Unverified | `backend/src/sockets` and tests | High |
| T-19 | Mobile WebView/map and location features | Implemented/Unverified | Mobile services/screens | Medium |
| T-20 | Offline emergency queue | Implemented/Unverified | Mobile services/tests | High |
| T-21 | Android widgets | Implemented/Unverified | `Unimeshzk/src/widgets` and Android project | Medium |
| T-22 | Landing page | Implemented/Unverified | `landing-page/` | Low |
| T-23 | Documentation set | Done | Root Markdown documents | Medium |

## In-progress

No repository field or issue tracker is present that definitively identifies an actively claimed task. The following areas are under development by evidence of source and test coverage:
- Native hardware integration verification.
- Production credential and infrastructure configuration.
- End-to-end safety and privacy validation.

## Pending

| ID | Action | Priority | Verification needed |
|---|---|---|---|
| P-01 | Run full backend test suite in a valid MongoDB environment | High | Command output |
| P-02 | Run mobile Jest suite | High | Command output |
| P-03 | Verify Firebase registration and JWT exchange | High | Device and integration test |
| P-04 | Verify TURN connectivity across restricted networks | High | Cross-network ICE test |
| P-05 | Verify watchdog FCM and Brevo delivery | High | Test device and provider receipt |
| P-06 | Complete native permission matrix | High | Android/iOS field test |
| P-07 | Add screenshot/visual regression coverage | Medium | Visual test runner |
| P-08 | Add accessibility audit | Medium | Automated and manual results |
| P-09 | Add production CI/CD | Medium | Workflow run |
| P-10 | Add secrets and dependency scanning | High | CI reports |

## Known bugs and defects

No current defect tracker or reproducible issue list is available from source. Do not infer additional bugs. See the GitHub issue workflow in [Contributing](CONTRIBUTING.md).

## Technical debt

1. Duplicate persistence abstraction: both Prisma and Mongoose are configured against MongoDB.
2. OTPs are retained only in a process memory map and expire without distributed storage.
3. Admin routes use session JWT authentication but do not define a separate administrator role in source.
4. Watchdog interval runs in one process; distributed instances need coordination.
5. Several route controllers contain broad error handling and should be measured before production.
6. Production infrastructure is not declared as code.

## Suggested next actions

1. Provision isolated test credentials and MongoDB.
2. Run backend and mobile tests.
3. Correct mismatches found by build/test output before adding features.
4. Complete an independent threat model and privacy review.
5. Add CI for build, test, lint, dependency audit, and secret checks.
6. Define a release and migration procedure using verified versions.
