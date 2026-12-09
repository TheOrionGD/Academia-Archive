# Product Requirements Document (PRD) - UNIMESHZK

## 1. Product overview and vision

UNIMESHZK is a React Native and Fastify application for creating, discovering, and coordinating nearby mutual-assistance or safety episodes. The implementation combines device registration, episode lifecycle management, spatial matching structures, temporary trust capsules, Socket.IO/WebRTC coordination, watchdog notifications, and an outcome record.

Repository components:
- `Unimeshzk/`: mobile application and native Android/iOS projects.
- `backend/`: Fastify REST API, MongoDB models, Socket.IO, and background services.
- `landing-page/`: Vite/React public website.
- `docs/` and root Markdown files: product and engineering documentation.

Related: [README](README.md), [Architecture](ARCHITECTURE.md), [User Flow](USER_FLOW.md), [Acceptance Criteria](ACCEPTANCE_CRITERIA.md).

## 2. Problem statement

Nearby assistance is often difficult to coordinate without sharing permanent identity or exact location too early. Emergency workflows also need live coordination, guardian notifications, offline fallbacks, and a record of outcomes.

## 3. Objectives

1. Register a device and authenticate subsequent backend requests.
2. Create and discover local assistance episodes.
3. Verify a helper through QR/device handshake and issue a temporary capsule.
4. Coordinate an active episode through REST and real-time signaling.
5. Record a minimal outcome and hash-chained audit event.
6. Alert guardians when a device-location ping stops.
7. Provide mobile safety, offline, hazard, and emergency tools.

## 4. Target users and personas

| Persona | Primary need | Implemented workflow |
|---|---|---|
| Requester | Request nearby help or report an emergency | Create episode, monitor status, cancel or close |
| Helper/Responder | Find and assist a nearby episode | Browse nearby episodes, complete handshake, redeem a capsule |
| Guardian | Receive alert information for a registered user | Register guardian data and receive watchdog notifications |
| Administrator | Inspect operational collections and audit consistency | Authenticated `/api/admin/*` routes |

No separate role model or role-based authorization is implemented beyond device-session JWT and route-specific access checks.

## 5. Functional requirements

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| FR-01 | Register a device with Firebase bearer auth and a SHA-256 fingerprint/public key | Implemented | `backend/src/routes/devices.ts` |
| FR-02 | Request and verify a short-lived device challenge | Implemented | `DeviceChallenge` model and device routes |
| FR-03 | Create, read, cancel, and threat-abort episodes | Implemented | Episode routes/controller |
| FR-04 | Query nearby episodes with coordinate/radius validation | Implemented | `/api/episodes/nearby` |
| FR-05 | Issue, redeem, revoke, and QR-verify capsules | Implemented | Capsule routes/controller |
| FR-06 | Log completed episode outcomes | Implemented | `/api/outcomes` |
| FR-07 | Upsert, upgrade, and retrieve profiles | Implemented | Profile routes/controller |
| FR-08 | Record location pings and guardian registrations | Implemented | Location routes/controller |
| FR-09 | Run signal-loss watchdog and notifications | Implemented source; external delivery unverified | `LocationWatchdogService` |
| FR-10 | Provide WebRTC ICE server configuration | Implemented source; TURN operational status unverified | `/api/webrtc/ice-servers` |
| FR-11 | Send email OTP | Implemented source; Brevo delivery unverified | `/api/auth/*` |
| FR-12 | Provide mobile safety hub features | Implemented source; device/field behavior unverified | React Native screens |
| FR-13 | Provide public landing page | Implemented | `landing-page/` |

## 6. Non-functional requirements

- **Type safety:** TypeScript is used across backend and mobile; strictness should be validated with builds.
- **Input validation:** Zod validates environment and selected route payloads.
- **Rate limiting:** Fastify global limit is 100 requests per 60 seconds.
- **Authentication:** Firebase bearer token for device registration; application bearer JWT for protected routes.
- **Privacy:** Raw coordinates are accepted for episode/location operations; the repository includes spatial/blinding fields but no independent privacy certification.
- **Availability:** Watchdog runs every 10 seconds in one backend process; distributed scheduling is not implemented.
- **Auditability:** Audit entries use hash-chain fields and a verification route.
- **Offline support:** Mobile queue and offline emergency functionality exist as source code and require field testing.

## 7. User stories

- As a requester, I can register my device before creating an episode.
- As a requester, I can create an episode with category, urgency, location, and SHARP verification fields.
- As a helper, I can search nearby episodes and complete a verification handshake.
- As a participant, I can receive a short-lived trust capsule and coordinate by real-time call/signaling.
- As a guardian, I can be registered for future location-signal-loss notifications.
- As an administrator or operator, I can inspect collections and verify audit-chain consistency.
- As a user, I can submit an outcome after episode completion.

## 8. Scope and limitations

**In scope:** backend API, MongoDB, mobile app, native builds, WebSocket/WebRTC signaling, public landing page, and documentation.

**Not established:** independent security audit, production deployment infrastructure, verified privacy guarantees, guaranteed emergency-response coverage, or role-based authorization for every admin route.

## 9. Dependencies and constraints

- MongoDB connection URL is mandatory.
- Firebase Admin is mandatory for Firebase verification in production.
- Ed25519 private/public keys are required in production.
- Native location, camera, biometrics, notification, and call permissions vary by platform.
- TURN/STUN and Brevo credentials are optional to the code but operationally affect features.

## 10. Success criteria

The project is successful when the backend builds, the database is reachable, authentication flows work, episode/capsule lifecycles complete, real-time signaling works on target networks, watchdog notifications reach configured channels, and mobile native builds pass on supported devices.

Current verification status is **mixed**: source and test files exist, but a complete production test run and field validation are not claimed here.
