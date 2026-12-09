# System Architecture - UNIMESHZK

## 1. Overview

UNIMESHZK is a monorepo containing a React Native client, Fastify backend, MongoDB persistence, real-time signaling, and a Vite landing page. It is a layered application, not a single-process full-stack binary.

Cross-references: [README](README.md), [Technology Stack](TECH_STACK.md), [Database Schema](DATABASE_SCHEMA.md), [API Documentation](API_DOCUMENTATION.md).

## 2. Architecture style

- Mobile presentation and navigation layer.
- REST API and WebSocket/application service layer.
- MongoDB document persistence.
- External Firebase, email, TURN/STUN, and map/device integrations.
- Background watchdog interval inside the backend process.

## 3. Component diagram

```mermaid
flowchart LR
  classDef ui fill:#F8F6F0,stroke:#C0C0C0,stroke-width:2px,color:#414A4C
  classDef core fill:#414A4C,stroke:#D4AF77,stroke-width:2px,color:#F8F6F0
  classDef ext fill:#C0C0C0,stroke:#C9A227,stroke-width:2px,color:#414A4C

  Mobile["React Native App"]:::ui --> REST["Fastify REST API"]:::core
  Mobile --> Socket["Socket.IO / WebRTC"]:::core
  Landing["Vite Landing Page"]:::ui --> Mobile
  REST --> Mongo["MongoDB / Mongoose"]:::core
  REST --> Prisma["Prisma MongoDB Client"]:::core
  REST --> Firebase["Firebase Admin"]:::ext
  REST --> Brevo["Brevo Email API"]:::ext
  REST --> Ice["STUN / TURN"]:::ext
  Socket --> Mobile
```

## 4. Frontend architecture

The mobile app uses:
- React Navigation native stack and bottom tabs.
- Zustand stores for auth, calls, episodes, location, rewards, theme, and frequent locations.
- API services and a central Axios client.
- Hardware integrations for keychain, biometrics, camera, location, notifications, widgets, and WebRTC.

Primary source: [Unimeshzk/src](Unimeshzk/src).

## 5. Backend architecture

`buildApp()` constructs Fastify, installs CORS and global rate limiting, sets the error handler, and registers route plugins:
- `/api/devices`
- `/api/episodes`
- `/api/capsules`
- `/api/outcomes`
- `/api/admin`
- `/api/profile`
- `/api/auth`
- `/api/locations`
- `/api/webrtc`

The server connects MongoDB, initializes signing keys, initializes Firebase, initializes Socket.IO, listens on `PORT`, and starts a 10-second watchdog interval.

Source: [backend/src/app.ts](backend/src/app.ts), [backend/src/server.ts](backend/src/server.ts).

## 6. Module responsibilities

| Module | Responsibility |
|---|---|
| Routes | Path, validation, authentication, controller dispatch |
| Controllers | Episode/device/capsule/location/outcome/profile behavior |
| Middleware | Firebase or device-session bearer verification, central errors |
| Models | Mongoose document structures |
| Prisma schema | Generated MongoDB client model definitions |
| Sockets | Real-time calls, presence, and signaling |
| Services | Keys, Firebase, risk, watchdog, ICE, location, and notifications |

## 7. Request-response lifecycle

```mermaid
sequenceDiagram
  participant M as Mobile
  participant F as Fastify
  participant A as Auth Middleware
  participant C as Controller
  participant D as MongoDB

  M->>F: HTTP request + bearer token
  F->>A: Authenticate
  alt valid
    A->>C: Attach device payload
    C->>D: Read or write
    D-->>C: Result
    C-->>M: JSON response
  else invalid
    A-->>M: 401 JSON error
  end
```

## 8. Data flow

Mobile creates or reads episode data and sends JSON to REST endpoints. Location pings update device-location records. Device and episode controllers use Mongoose/Prisma models and write audit entries. Socket.IO carries real-time signaling independently of the REST database flow.

## 9. Authentication and authorization

1. Firebase ID token authenticates device registration.
2. Backend issues or generates a device session JWT.
3. Protected REST routes verify the JWT and attach `req.devicePayload.sub`.
4. Episode cancellation verifies requester ownership.
5. No separate role claim or administrator authorization model is present in the source.

## 10. Deployment architecture

The repository does not define a complete production topology. A plausible deployment is Fastify on a Node host, MongoDB Atlas or MongoDB, mobile app-store builds, a Vite static landing host, Firebase, and TURN/STUN. These are not all operationally verified and must not be described as deployed infrastructure.

## 11. Known limitations

- CORS is unrestricted (`origin: '*'`) in source.
- Global rate limit is in-memory at 100 requests per minute per Fastify process.
- OTP state is process memory.
- Watchdog and WebSocket state are process-local.
- No container orchestration or distributed worker system is declared.
- Mongoose and Prisma both access MongoDB.
- A Redis/BullMQ worker is not part of the implemented source despite older comments that mentioned it.
