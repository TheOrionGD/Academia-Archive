# Database Schema - UNIMESHZK

This document includes only models implemented in Mongoose or Prisma source.

Related: [Architecture](ARCHITECTURE.md), [API Documentation](API_DOCUMENTATION.md), [.env.example](.env.example).

## 1. Database technology

- MongoDB/MongoDB Atlas through `DATABASE_URL`.
- Mongoose runtime models.
- Prisma MongoDB datasource and generated client.
- The same conceptual entities are represented in both schema systems; confirm migrations and runtime usage before deployment.

## 2. Entity relationships

```mermaid
erDiagram
  DEVICE ||--o| PROFILE : has
  DEVICE ||--o{ EPISODE : creates
  DEVICE ||--o{ CAPSULE : receives
  EPISODE ||--o{ CAPSULE : has
  EPISODE ||--o{ OUTCOME : has
  EPISODE ||--o{ AUDIT_LOG : has
  DEVICE ||--o{ DEVICE_LOCATION : reports
  DEVICE ||--o{ GUARDIAN : registers
  DEVICE ||--o{ DEVICE_CHALLENGE : verifies
```

## 3. Mongoose entities

### Device

| Field | Type | Required | Notes |
|---|---|---|---|
| `_id` | ObjectId | yes | Mongoose identifier |
| `deviceFingerprintHash` | String | yes | Unique |
| `publicKey` | String | yes | |
| `phoneHash` | String | no | |
| `isQuarantined` | Boolean | no | Default false |
| `suspiciousCount` | Number | no | Default 0 |
| `harmlessnessScore` | Number | no | Default 100 |
| `createdAt` | Date | no | Default now |
| `lastSeenAt` | Date | no | |

### Episode

| Field | Type | Required | Notes |
|---|---|---|---|
| `requesterDeviceId` | ObjectId ref Device | yes | |
| `category` | String | yes | Route validates medical/transport/general/emergency |
| `urgency` | Number | yes | Route validates 1-5 |
| `status` | String | no | Default pending |
| `latitude`, `longitude` | Number | yes | Route range validation |
| `location.coordinates` | Number[] | no | `[longitude, latitude]` |
| `radiusMeters` | Number | no | Default 500; route 50-50000 |
| `blindedGridSigs` | String | no | Required by episode create route |
| `helperValidationKey` | String | no | Required by episode create route |
| `gridCellsJson` | String | no | Required by episode create route |
| `usedQrNonces` | String[] | no | Default empty |
| `isDuress` | Boolean | no | Default false |
| `acousticSampleHash` | String | no | |
| `ambientNoiseLevel` | Number | no | |
| `createdAt`, `expiresAt` | Date | expiry required | |

Episode has a `2dsphere` index on `location`.

### Capsule

| Field | Type | Required | Notes |
|---|---|---|---|
| `episodeId` | ObjectId ref Episode | yes | |
| `helperDeviceId` | ObjectId ref Device | yes | |
| `signedTokenHash` | String | yes | |
| `status` | String | no | Default issued |
| `blindedGridCell` | String | no | |
| `issuedAt`, `expiresAt` | Date | expiry required | |
| `redeemedAt` | Date | no | |

### Outcome

| Field | Type | Required | Notes |
|---|---|---|---|
| `episodeId` | ObjectId ref Episode | yes | |
| `result` | String | yes | success/failure and safety states |
| `category` | String | yes | |
| `riskLevel` | Number | no | Route validates 1-5 |
| `completedInWindow` | Boolean | yes | |
| `createdAt` | Date | no | |

### AuditLog

| Field | Type | Required | Notes |
|---|---|---|---|
| `eventType` | String | yes | |
| `episodeId` | ObjectId ref Episode | no | |
| `prevHash` | String | yes | |
| `entryHash` | String | yes | SHA-256 content |
| `createdAt` | Date | no | |

### Profile

| Field | Type | Required | Notes |
|---|---|---|---|
| `deviceId` | ObjectId ref Device | yes, unique | |
| `firebaseUid` | String | no | |
| `firstName`, `lastName` | String | yes | |
| `email`, `phone` | String | no | |
| `isAnonymous` | Boolean | no | Default true |
| `medicalNotes` | String | no | |
| `createdAt`, `updatedAt` | Date | no | |

### DeviceChallenge

| Field | Type | Required | Notes |
|---|---|---|---|
| `challenge` | String | yes, unique | |
| `deviceId` | ObjectId ref Device | yes | |
| `createdAt` | Date | no | MongoDB TTL expires after 60 seconds |

### Guardian

| Field | Type | Required | Notes |
|---|---|---|---|
| `deviceId` | ObjectId ref Device | yes | |
| `userFullName`, `fullName`, `phone`, `relationship` | String | yes | |
| `email`, `fcmToken` | String | no | |
| `createdAt` | Date | no | |

### DeviceLocation

| Field | Type | Required | Notes |
|---|---|---|---|
| `deviceId` | ObjectId ref Device | yes, unique | |
| `latitude`, `longitude` | Number | yes | |
| `accuracy`, `batteryLevel` | Number | no | |
| `isActiveSession` | Boolean | no | Default true |
| `signalLostAlertSent` | Boolean | no | Default false |
| `retryCount` | Number | no | Default 0 |
| `lastPingAt` | Date | no | Default now |

## 4. Prisma entities

The Prisma schema declares `Device`, `Episode`, `Capsule`, `Outcome`, `AuditLog`, and `Profile`. Field names generally map to Mongoose concepts, but Prisma field names and Mongoose runtime fields should be compared before dual-runtime use.

## 5. Data lifecycle

- Devices register or re-register.
- Episodes are pending/matched/active/completed/expired/cancelled according to application logic.
- Capsules progress from issued to redeemed/expired/revoked.
- Outcomes are append records tied to an episode.
- Audit entries are append-only in application use and hash-verifiable.
- Challenges expire after 60 seconds.
- No seed data or migration seed script is included.

## 6. Integrity considerations

- Unique device fingerprint and profile/device pair.
- ObjectId references define logical relationships.
- Audit-chain consistency is verified by admin route logic.
- External deletion/cascade behavior is model-specific and should be reviewed.
