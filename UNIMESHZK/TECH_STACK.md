# Technology Stack - UNIMESHZK

This document distinguishes declared dependencies from integrations that have been operationally verified.

Related: [Architecture](ARCHITECTURE.md), [Database Schema](DATABASE_SCHEMA.md), [API Documentation](API_DOCUMENTATION.md), [.env.example](.env.example).

## 1. Languages

- TypeScript
- JavaScript
- HTML/CSS
- Kotlin/Java for Android
- Swift/Objective-C for iOS
- Ruby for iOS Fastlane/build tooling
- Prisma Schema

## 2. Mobile/client

| Technology | Declared version | Purpose | Status |
|---|---:|---|---|
| React | `19.2.3` | UI runtime | Implemented |
| React Native | `0.86.0` | Native mobile framework | Implemented |
| Expo/Metro | `^57.0.13` | Metro and web tooling | Configured |
| React Navigation | `^7.x` | Stack/tabs navigation | Implemented |
| Zustand | `^5.0.14` | State management | Implemented |
| Axios | `^1.7.9` | HTTP client | Implemented |
| React Native Keychain | `^10.0.0` | Secure key storage | Implemented source |
| React Native Biometrics | `^3.0.1` | Biometric prompts | Implemented source |
| Vision Camera | `^5.2.1` | Camera/QR input | Configured |
| Firebase App/Auth | `^25.1.0` | Firebase client integration | Configured |
| Google Sign-In | `^16.1.4` | Google OAuth client | Configured |
| Notifee | `^9.1.8` | Native notifications | Implemented source |
| Socket.IO client | `^4.8.4` | Real-time events | Implemented |
| React Native WebRTC | `^124.0.8` | Peer call/audio | Implemented source |

## 3. Backend

| Technology | Declared version | Purpose | Status |
|---|---:|---|---|
| Fastify | `^5.10.0` | HTTP server | Implemented |
| TypeScript/TSX | `^5.8.3` / `^4.23.1` | Backend runtime/build | Implemented |
| Zod | `^4.4.3` | Environment/route validation | Implemented |
| Prisma | `^6.4.1` | MongoDB Prisma client/schema | Configured |
| Mongoose | `^9.8.0` | MongoDB runtime models | Implemented |
| Socket.IO | `^4.8.3` | Real-time signaling | Implemented source |
| Firebase Admin | `^14.1.0` | Firebase verification/notifications | Configured |
| TweetNaCl | `^1.0.3` | Ed25519 primitives | Implemented source |
| `jose` | `^6.2.3` | JWS/JWT operations | Implemented source |
| `@fastify/rate-limit` | `^11.1.0` | Global rate limiting | Configured |

## 4. Database

- MongoDB/MongoDB Atlas, configured through `DATABASE_URL`.
- Prisma datasource provider `mongodb`.
- Mongoose collections and models.
- No SQL migration system is used.
- Mongoose TTL expires challenge data after 60 seconds.

See [Database Schema](DATABASE_SCHEMA.md).

## 5. Authentication

- Firebase ID bearer token on `/api/devices/register`.
- Fastify application JWT bearer token on protected REST routes.
- Ed25519 public/private keypair support.
- Device challenge with 60-second TTL.
- Short-lived trust capsules.

Firebase, signing keys, and JWT behavior require operational credentials and tests for final verification.

## 6. AI/ML

No AI/ML runtime dependency or trained model is present in the repository. Mermaid and documentation diagrams are not AI systems.

## 7. External integrations

| Integration | Source evidence | Operational status |
|---|---|---|
| Firebase Authentication/Admin | Client/backend dependencies and route middleware | Configured, credentials required |
| Google Sign-In | Mobile dependency/configuration | Configured, project credentials required |
| Firebase Cloud Messaging | Backend/mobile Firebase and Notifee source | Configured, delivery unverified |
| Brevo | HTTP API in auth/watchdog code | Configured, delivery unverified |
| Google/Cloudflare STUN | Default ICE servers | Configured; network behavior unverified |
| Coturn TURN via secret/preconfigured credentials | `IceServerService` | Optional; not proven operational |
| Cellular SMS | Mobile safety feature source | Implemented source; carrier behavior unverified |

## 8. Build and test tools

Backend:
- `npm run dev`
- `npm run build`
- `npm run test:all`
- ESLint, Prettier, TypeScript, Prisma

Mobile:
- `npm start`, `npm run android`, `npm run ios`, `npm run web`
- Jest
- Gradle and CocoaPods/Xcode
- `patch-package`

Landing:
- Vite
- React
- `gh-pages`

## 9. Infrastructure

- Native Android and iOS project directories.
- MongoDB.
- Optional external cloud providers.
- Landing page deploy script targets GitHub Pages.
- No complete Docker, Kubernetes, Terraform, or production CI/CD infrastructure is included in source.
