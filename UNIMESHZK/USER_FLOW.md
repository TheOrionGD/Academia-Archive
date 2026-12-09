# User Flow Documentation - UNIMESHZK

## 1. Roles

| Role | Permission/evidence in source |
|---|---|
| Requester | Device-session JWT; episode create/cancel |
| Helper/Responder | Device-session JWT; nearby search and capsule/handshake routes |
| Guardian | Guardian registration; notification target |
| Administrator | Any valid session JWT on `/api/admin/*`; no separate admin-role check |

See [API Documentation](API_DOCUMENTATION.md), [Database Schema](DATABASE_SCHEMA.md), [Acceptance Criteria](ACCEPTANCE_CRITERIA.md).

## 2. Onboarding

```mermaid
flowchart TD
  A["Splash"] --> B["Welcome"]
  B --> C["Authentication"]
  C --> D["Device Registration"]
  D --> E["Main Dashboard"]
  C -->|Failure| F["Retry Authentication"]
  F --> C
```

The source navigator includes Splash, Welcome, Google authentication success, and Main tabs.

## 3. Registration and login

1. The mobile app starts at Splash.
2. Welcome/authentication continues to Google/Firebase or profile-related flows.
3. The device obtains a Firebase credential for `/api/devices/register` if Firebase configuration is available.
4. The backend registers/re-registers the device fingerprint and public key.
5. A session JWT is used for protected routes.

Operational Firebase behavior is **configured but unverified** until credentials and tests are run.

## 4. Main navigation

The bottom tabs are:
- Dashboard
- Safety Hub
- Respond
- History
- Settings

Stack routes provide Create Request, Searching, Nearby Requests, Handshake, Emergency Request, Feedback, Emergency Contacts, Government Numbers, Women Safety, Offline Emergency, Frequent Locations, Hazard Map, Timed Safety Guard, Connections, and Fake Call.

## 5. Requester episode flow

```mermaid
sequenceDiagram
  participant R as Requester
  participant App as Mobile
  participant API as Fastify
  participant DB as MongoDB

  R->>App: Enter category, urgency, location, context
  App->>API: POST /api/episodes
  API->>DB: Create episode
  DB-->>API: Episode ID/status
  API-->>App: Episode response
  App->>R: Searching/active episode UI
```

The create route requires a valid JWT and SHARP fields (`blindedGridSigs`, `helperValidationKey`, `gridCellsJson`) in source.

## 6. Responder flow

1. The helper opens Respond/Nearby Requests.
2. The app submits latitude, longitude, and optional radius.
3. The API returns nearby episode candidates.
4. The helper opens a handshake.
5. QR/device verification is completed.
6. The requester/helper workflow issues a trust capsule.
7. The active episode uses real-time signaling and call state.

## 7. Capsule flow

```mermaid
flowchart LR
  A["Handshake Verification"] --> B["Issue Capsule"]
  B --> C["Redeem Capsule"]
  C --> D["Active Episode"]
  D --> E["Outcome"]
  B --> F["Revoke or Expire"]
```

## 8. Safety hub flow

Users can navigate to:
- Emergency Contacts
- Government Emergency Numbers
- Women Safety
- Offline Emergency
- Hazard Map
- Timed Safety Guard
- Fake Call
- Frequent Locations
- Unified Safety Hub

Availability and native permissions must be verified per platform.

## 9. Location and watchdog flow

1. The app sends `/api/locations/ping`.
2. The backend updates or creates a `DeviceLocation`.
3. The watchdog scans every 10 seconds.
4. A location not pinged for 15 seconds triggers configured guardian notifications.
5. FCM and Brevo delivery depend on external configuration.

## 10. Outcome and logout

- The feedback screen submits an outcome through `/api/outcomes`.
- The episode and capsule lifecycle ends according to cancel, redeem, revoke, expire, or completion logic.
- Logout/session behavior is controlled by mobile auth/theme/stores; no dedicated server logout route is present.

## 11. Error and exception paths

- Invalid email or OTP: `400/401` OTP errors.
- Missing/invalid bearer JWT: `401`.
- Invalid body/query: `400 VALIDATION_ERROR`.
- Episode not found/owner mismatch: controller-specific errors.
- Firebase unavailable or invalid token: `401 INVALID_FIREBASE_TOKEN`.
- Database failure: controller/internal error.
- Offline data: local queue where implemented; no guaranteed server delivery.
