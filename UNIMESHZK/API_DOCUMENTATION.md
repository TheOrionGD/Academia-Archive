# API Documentation - UNIMESHZK

## 1. Overview

The backend is Fastify 5 and defaults to port `5000` when `PORT` is not set. REST routes are prefixed under `/api`; health and root routes are top-level.

Related: [Architecture](ARCHITECTURE.md), [Database Schema](DATABASE_SCHEMA.md), [.env.example](.env.example).

## 2. Base URL and versioning

- Development base: `http://localhost:5000`
- No formal URL-based API version is implemented.
- CORS allows all origins in source.

## 3. Authentication

| Mechanism | Header | Routes |
|---|---|---|
| Firebase ID token | `Authorization: Bearer <firebase-id-token>` | `POST /api/devices/register` |
| Device session JWT | `Authorization: Bearer <jwt>` | Episodes, capsules, outcomes, profile, locations, guarded WebRTC/admin routes |

JWT verification attaches `devicePayload.sub`. Missing or invalid bearer tokens return `401`.

## 4. Global behavior

- JSON request/response format.
- Global rate limit: 100 requests per minute.
- CORS methods: GET, POST, PATCH, DELETE, OPTIONS.
- Standard errors:

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "description"
  }
}
```

No response envelope is enforced uniformly across every route.

## 5. System routes

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/` | No | Welcome message and static version `1.0.0` |
| GET | `/favicon.ico` | No | Returns HTTP 204 |
| GET | `/health` | No | Database ready state, uptime, timestamp |

## 6. Device routes

| Method | Path | Auth | Body/query |
|---|---|---|---|
| POST | `/api/devices/register` | Firebase token | `deviceFingerprintHash` 64-char string, `publicKey`, optional `phoneHash` |
| POST | `/api/devices/challenge` | JWT | No body |
| POST | `/api/devices/verify` | JWT | `challenge`, `signature` |

Challenge endpoint rate limit: 5 requests per minute.

## 7. Episode routes

| Method | Path | Auth | Payload |
|---|---|---|---|
| POST | `/api/episodes` | JWT | `category`, `urgency`, optional `context`, `latitude`, `longitude`, `radiusMeters`, `blindedGridSigs`, `helperValidationKey`, `gridCellsJson`, optional duress/signature fields |
| GET | `/api/episodes/nearby` | JWT | `latitude`, `longitude`, `radiusMeters` query values |
| GET | `/api/episodes/:id` | JWT | Episode ID |
| PATCH | `/api/episodes/:id/cancel` | JWT | Episode ID; requester ownership required |
| POST | `/api/episodes/:id/threat-abort` | JWT | Episode ID; helper device ID in JWT |

Create category values: `medical`, `transport`, `general`, `emergency`. Urgency: integer 1-5. Radius: integer 50-50000, default 500. Latitude and longitude cannot both be zero.

## 8. Capsule routes

| Method | Path | Auth | Payload |
|---|---|---|---|
| POST | `/api/capsules/issue` | JWT | `episodeId`, `helperDeviceId`, verification data |
| POST | `/api/capsules/redeem` | JWT | `capsuleToken` |
| POST | `/api/capsules/:id/revoke` | JWT | Capsule ID |
| POST | `/api/capsules/verify-qr` | JWT | QR payload accepted by controller |

Issue verification data:
```json
{
  "qrToken": "string",
  "blindedGridCell": "string",
  "latitude": 12.9716,
  "longitude": 77.5946
}
```

## 9. Outcome routes

| Method | Path | Auth | Body |
|---|---|---|---|
| POST | `/api/outcomes` | JWT | `episodeId`, `result`, `category`, optional `riskLevel`, `completedInWindow` |

`result` values: `success`, `failure`, `SAFE_RESOLVED`, `SUSPICIOUS_BEHAVIOR`, `ACTIVE_THREAT`. Category values match episode categories. Risk level 1-5.

## 10. Profile routes

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/api/profile` | JWT | Upsert profile |
| POST | `/api/profile/upgrade` | JWT | Upgrade profile with mandatory guardian fields |
| GET | `/api/profile` | JWT | Fetch profile for device |

## 11. Location routes

| Method | Path | Auth | Body |
|---|---|---|---|
| POST | `/api/locations/ping` | JWT | `latitude`, `longitude`, optional `accuracy`, `batteryLevel` |
| POST | `/api/locations/guardians` | JWT | `userFullName`, `fullName`, `phone`, `relationship`, optional email/FCM |
| POST | `/api/locations/watchdog/scan` | JWT | No body |

## 12. WebRTC route

| Method | Path | Auth | Response |
|---|---|---|---|
| GET | `/api/webrtc/ice-servers` | JWT | `success`, `iceServers` |

Default STUN servers are Google and Cloudflare. TURN entries are returned only when corresponding environment variables are configured.

## 13. Authentication OTP routes

| Method | Path | Auth | Body |
|---|---|---|---|
| POST | `/api/auth/send-email-otp` | No | `email` |
| POST | `/api/auth/verify-email-otp` | No | `email`, `otp` |

OTP is a 7-digit code, valid for 10 minutes in an in-memory map. Development responses may include `devOtp`.

## 14. Admin routes

All `/api/admin/*` routes require a valid JWT. They do not establish a separate admin-role check in source.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/admin/guardians` | Paginated devices |
| GET | `/api/admin/sos-alerts` | Paginated episodes |
| GET | `/api/admin/jit-credentials` | Paginated capsules |
| GET | `/api/admin/audit-ledgers` | Paginated audit verification |
| GET | `/api/admin/dashboard` | Dashboard counts |
| GET | `/api/admin/audit-chain` | Audit verification result |
| GET | `/api/admin/devices` | Paginated devices |
| GET | `/api/admin/capsules` | Paginated capsules |
| GET | `/api/admin/outcomes` | Paginated outcomes |
| GET | `/api/admin/episodes` | Paginated episodes |
| POST | `/api/admin/simulate/episode` | Create simulation episode |
| POST | `/api/admin/simulate/checkin` | Update simulation check-in |
| POST | `/api/admin/simulate/corrupt` | Corrupt a simulation audit log |
| POST | `/api/admin/simulate/reset` | Reset simulation collections |
| POST | `/api/admin/wipe-database` | Destructive administrative wipe |

The wipe/simulation routes are high-impact. The source does not enforce an admin role or confirm a production guard. Do not expose them publicly.

## 15. Status codes

- `200` success
- `204` favicon
- `400` validation/error
- `401` missing/invalid bearer token
- `404` missing resource
- `500` controller/internal failure

## 16. Webhooks and external integrations

No inbound webhook endpoint is implemented. Outbound integrations include Brevo email and Firebase Admin/FCM source code. TURN credentials are generated/returned rather than delivered through a webhook.
