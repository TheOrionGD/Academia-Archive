<table align="center" width="100%">
  <tr>
    <td align="center" style="border: 2px solid #C9A227; padding: 28px; background-color: #414A4C;">
      <h1 align="center"><strong>UNIMESHZK</strong></h1>
      <p align="center">
        <em>Privacy-preserving peer proximity and safety assistance across mobile and web</em>
      </p>
    </td>
  </tr>
</table>

---

<p align="center">
  <img src="Unimeshzk/assets/logo_converted.png" alt="UNIMESHZK â€” Project Banner" width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-C9A227?style=flat-square" alt="License" /></a>
  <img src="https://img.shields.io/badge/Status-Active%20Development-C0C0C0?style=flat-square" alt="Status" />
  <img src="https://img.shields.io/badge/Built%20With-TypeScript-D4AF77?style=flat-square" alt="Technology" />
</p>

<p align="center">
  <strong>A full-stack safety and mutual-assistance platform for nearby strangers.</strong>
</p>

---

## Documentation

| Document | Purpose |
|---|---|
| [PRD.md](PRD.md) | Product requirements and implementation status |
| [DESIGN.md](DESIGN.md) | UI/UX visual and interaction specification |
| [TECH_STACK.md](TECH_STACK.md) | Verified dependencies and integrations |
| [TASK.md](TASK.md) | Feature progress, bugs, and technical debt |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Internal system structure and data flow |
| [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md) | Verified MongoDB models and relationships |
| [API_DOCUMENTATION.md](API_DOCUMENTATION.md) | Backend REST and WebSocket reference |
| [USER_FLOW.md](USER_FLOW.md) | User journeys and exception paths |
| [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) | Testable feature requirements |
| [.env.example](.env.example) | Safe environment-variable template |
| [CHANGELOG.md](CHANGELOG.md) | Verified Git history |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Repository workflow and development commands |
| [SECURITY.md](SECURITY.md) | Security controls and reporting |

**Status labels:** **Implemented** means source code exists; **Configured** means an integration or tool is declared but not proven end-to-end; **Unverified** means tests or operational behavior are not confirmed; **Planned** means not implemented in the repository.

## 1. Project Title and Tagline

### UNIMESHZK

**UNIMESHZK** is a cross-platform software system designed to help people discover and assist nearby peers while limiting disclosure of personal and location data. The repository combines a React Native client, a TypeScript/Fastify backend, real-time signaling, cryptographic identity, and a Vite-powered public landing page.

The implementation is focused on mutual aid, emergency coordination, timed safety journeys, hazard reporting, and privacy-preserving proximity matching. It includes mobile, Android, iOS, web, and backend components, with supporting technical and product documentation.

**Tagline:** Privacy-preserving peer proximity and safety assistance.

| Project information | Details |
|---|---|
| Project name | UNIMESHZK |
| Project category | Mobile safety and mutual-assistance platform |
| Primary domain | Proximity networking, personal safety, real-time assistance |
| Development status | Active development |
| Primary language | TypeScript |
| Main framework | React Native 0.86 and Fastify 5 |
| Repository | [TheOrionGD/Unimeshzk](https://github.com/TheOrionGD/Unimeshzk) |
| License | MIT |

### Project identity

UNIMESHZK differs from a conventional social-networking or emergency application by combining a hardware-oriented device identity model, short-lived trust capsules, BCH-based spatial matching concepts, real-time peer communication, and a safety-specific mobile workflow.

The project is intended for people who need timely local assistance and for nearby responders who can provide that assistance. It also provides safety tools such as emergency contacts, fake-call support, timed guards, offline emergency actions, hazard reporting, and government emergency-number reference.

The repository represents a complete multi-component implementation: a mobile application, backend API and WebSocket service, MongoDB persistence, and a public marketing website.

### Project objectives

1. Enable privacy-aware discovery of nearby assistance requests.
2. Coordinate requester and responder interactions with temporary cryptographic authorization.
3. Provide emergency, escort, hazard, and offline safety workflows.
4. Record auditable lifecycle events and discourage harmful or fraudulent behavior.

---

## 2. Visual Showcase

### Primary application preview

![UNIMESHZK logo](Unimeshzk/assets/logo_converted.png)

*Figure 1: The verified UNIMESHZK application logo stored in the mobile assets directory.*

### Additional visual references

| Preview | Description |
|---|---|
| ![UNIMESHZK logo](Unimeshzk/assets/logo.png) | Original project logo asset |
| ![UNIMESHZK bootsplash](Unimeshzk/assets/bootsplash/logo@3x.png) | Android bootsplash/logo asset |

### Architecture preview

```mermaid
flowchart LR
    Mobile["React Native client"] --> API["Fastify REST API"]
    Mobile --> Socket["Socket.IO signaling"]
    API --> Mongo["MongoDB / Mongoose"]
    API --> Prisma["Prisma models"]
    API --> Firebase["Firebase Admin"]
    API --> Brevo["Brevo email alerts"]
    Socket --> Mobile
    Landing["Vite landing page"] --> Mobile
```

*Figure 2: Verified high-level component relationships in the repository.*

### Visual asset information

- Main interface: Mobile-first React Native interface with dashboard, safety hub, responder, history, and settings tabs.
- Navigation: React Navigation native stack and bottom tabs.
- Primary workflow: Authenticate, create or discover an episode, perform a handshake, coordinate safely, and submit feedback.
- Responsive behavior: Mobile layout with native Android and iOS projects; Expo Metro and React Native Web support are included.
- Design characteristics: Bottom-tab navigation, native screens, themed Zustand stores, QR handshakes, maps, and status-oriented safety workflows.

---

## 3. About the Project

### Project overview

UNIMESHZK is a monorepo containing a mobile application, backend service, landing website, technical specifications, database documentation, test suites, and deployment assets. It is not limited to a simple location-sharing app: it includes temporary authorization, real-time communication, privacy-oriented proximity encoding, guardian alerts, and post-interaction outcomes.

### Problem statement

People in physical proximity can provide fast help, but ordinary social and messaging channels may expose identity or location, create friction, or provide weak evidence of the safety and legitimacy of an interaction. Emergency and mutual-aid workflows also need to work across fragmented devices and intermittent network conditions.

### Proposed solution

The project combines proximity discovery, cryptographic device identity, short-lived trust grants, real-time signaling, native hardware integration, and server-side risk and watchdog services. Nearby responders receive access to an assistance context only through a coordinated, verifiable workflow.

### Target audience

- People requesting nearby everyday or emergency assistance.
- Nearby community responders and helpers.
- Users maintaining emergency contacts and timed safety journeys.
- Developers and reviewers evaluating privacy-preserving peer-network and mobile safety architectures.

### Project scope

The repository covers the mobile experience, REST API, database models, WebRTC/WebSocket signaling, cryptographic key handling, browser landing page, documentation, and automated tests. Production operations still require provisioning of MongoDB, signing keys, Firebase credentials, TURN/STUN services, and deployment infrastructure.

### Current implementation status

- Implemented: React Native client, Fastify backend, MongoDB models, REST routes, Socket.IO/WebRTC signaling, Zustand stores, mobile safety screens, and landing page.
- Configured: Jest and Node test suites, native Android/iOS projects, release scripts, and environment validation.
- Partially dependent on external services: Firebase Authentication/Admin, Google Sign-In, FCM, Brevo email, TURN/STUN, and map/provider services.
- Active development: User verification and production-readiness details may evolve; review the repository's code and current tests before deployment.

---

## 4. Why This Project Matters

### Practical problem

Traditional emergency and peer-assistance flows often require exposing permanent contact information or exact location too early. In untrusted situations, that creates privacy, harassment, and physical-safety risks.

### Existing challenges

- Sensor drift makes exact-coordinate matching unreliable.
- Static identities and permanent location sharing increase surveillance risk.
- Real-time assistance requires coordination across changing network conditions.
- Malicious actors may fabricate urgent requests or attempt to lure responders.
- Emergency alerts must reach guardians without unnecessarily exposing all users.

### Project approach

UNIMESHZK uses hardware-bound and device-derived identity concepts, limited-lived signed capsules, blur-prone proximity data, behavioral risk checks, and auditable episode events. The mobile client provides an explicit consent and feedback lifecycle rather than relying only on continuous tracking.

### Expected benefits

- Reduced disclosure of permanent identity and exact location.
- Faster matching and communication between people nearby.
- Clear episode status, responder state, and outcome recording.
- Integrated fallback channels for SMS, offline actions, and guardians.

### Limitations and practical considerations

- No cryptographic or privacy claim should be interpreted without threat-model review.
- Mobile biometric, hardware-keystore, camera, location, and WebRTC behavior varies by device.
- A matching implementation must be validated in realistic field conditions.
- External service availability and credential security remain operational responsibilities.

---

## 5. Key Features

### Feature 01 â€” Privacy-aware proximity matching

**Purpose:** Match nearby requesters and responders without directly exchanging raw coordinate data.

**Description:** The backend and client include SHARP/BCH-related spatial utilities, blinded spatial signatures, grid syndromes, Bloom-filter-oriented data structures, and nearby episode discovery.

**How it works:**

1. A requester creates an episode with category, urgency, and location context.
2. Spatial values are converted into privacy-oriented matching structures.
3. The backend identifies or exposes candidate episodes within an approved radius.
4. A requester and responder proceed through explicit handshake and capsule issuance.

**Technical implementation:** TypeScript, MongoDB, `bch`/Galois utilities, episode routes, mobile location services, and nearby-request screens.

**User benefit:** Reduces unnecessary raw-location disclosure.

**Implementation status:** Implemented and repository-verified; production efficacy requires field testing.

### Feature 02 â€” Cryptographic identity and trust capsules

**Purpose:** Establish temporary, verifiable authorization for an assistance interaction.

**Description:** The system registers device public keys and uses Ed25519/JWS-oriented signing with short-lived capsules linked to episodes and devices.

**How it works:**

1. A device derives or registers a hardware-oriented keypair and fingerprint.
2. A responder completes a QR or device handshake.
3. The backend issues a signed, limited-lived token reference.
4. Capsule status is redeemed, expired, or revoked through the episode lifecycle.

**Technical implementation:** TweetNaCl, `jose`, `react-native-keychain`, `react-native-biometrics`, device routes, and capsule routes.

**User benefit:** Creates scoped trust without permanently exchanging identities.

**Implementation status:** Implemented and partially verified through test suites.

### Feature 03 â€” Real-time coordination

**Purpose:** Maintain live episode and peer-call state.

**Description:** Socket.IO and WebRTC signaling support episode updates and peer communication.

**How it works:**

1. The backend initializes Socket.IO with the Fastify HTTP server.
2. Clients join episode or signaling channels.
3. State and signaling events are exchanged in real time.
4. The active episode screen updates status and interaction controls.

**Technical implementation:** Socket.IO 4, `socket.io-client`, Fastify, WebRTC, and native/mobile signaling services.

**User benefit:** Allows continuous coordination during an active event.

**Implementation status:** Implemented and covered by selected tests.

### Feature 04 â€” Safety hub and guardian notifications

**Purpose:** Provide proactive personal-safety tools and alerts.

**Description:** Emergency contacts, timed safety guards, hazard maps, offline actions, government numbers, fake calls, and watchdog notifications are included.

**Technical implementation:** React Native screens, location services, Notifee, Firebase Cloud Messaging, Brevo email, and the backend watchdog service.

**User benefit:** Offers multiple ways to prepare for, respond to, or exit risky situations.

**Implementation status:** Implemented with external-service dependencies.

### Feature inventory

| Feature | Module | Status | Verification evidence |
|---|---|---|---|
| SHARP spatial matching utilities | Backend utilities and episode services | Implemented | Repository source and Sharp tests |
| Ed25519/Trust capsule workflow | Device, capsule, key, and crypto services | Implemented | Backend/mobile tests |
| Real-time event coordination | Socket.IO and mobile stores | Implemented | Signaling and call tests |
| Emergency and safety screens | React Native screens | Implemented | Navigator and component tests |
| Guardian signal-loss watchdog | LocationWatchdogService | Implemented | `locationWatchdog.test.ts` |
| Offline emergency queue | Mobile async/offline services | Implemented | Repository services and tests |
| Hazard reporting and map | Hazard screen and backend routes | Implemented | Source modules and API tests |
| Public landing page | `landing-page/` | Implemented | Vite build configuration |

### Supporting capabilities

- Zustand state management for authentication, episodes, calls, locations, themes, and frequent places.
- QR and barcode scanning for handshake workflows.
- Android widgets and native emergency integrations.
- Hash-chained tamper-evident audit logging.
- Administrative authentication and audit routes.
- Mobile and backend test automation.
- Technical, privacy, security, architecture, API, and database documentation.

---

## 6. How It Works

### System execution overview

The mobile application initializes configuration and Zustand stores, registers or restores device identity, authenticates the user, and opens the primary safety navigation. Requesters create episodes; responders browse nearby episodes; both proceed through handshake and capsule workflows; the active episode is coordinated in real time and closed with feedback and outcome data.

### Primary execution lifecycle

```mermaid
flowchart TD
    A["Mobile app startup"] --> B["Authentication and device registration"]
    B --> C{"Create or respond?"}
    C -->|Create| D["Create and publish episode"]
    C -->|Respond| E["Discover nearby episodes"]
    D --> F["Spatial and risk processing"]
    E --> F
    F --> G["Handshake and QR verification"]
    G --> H["Issue or redeem trust capsule"]
    H --> I["Real-time active episode"]
    I --> J["Watchdog and safety checks"]
    J --> K["Feedback and outcome"]
```

*This flow represents the repository's main implemented modules and is not a claim of a third-party production deployment.*

### Request processing

1. **Input:** Mobile actions, REST payloads, QR payloads, location updates, and socket events.
2. **Validation:** Zod environment validation and route/controller validation.
3. **Processing:** Authentication, episode matching, risk evaluation, capsule issuance, and signaling.
4. **Persistence:** MongoDB through Mongoose and/or Prisma-generated data access.
5. **Response:** JSON API responses and real-time Socket.IO events.
6. **Error handling:** Central Fastify error handling, route-level guards, and mobile interceptors.

### Component interaction

The React Native client communicates with Fastify over HTTP and Socket.IO. The backend accesses MongoDB, generates or verifies cryptographic material, initializes Firebase Admin for notifications, sends Brevo email alerts, and coordinates WebRTC signaling. The landing page is independently served as a Vite application.

### Data lifecycle

Device and episode records are created by the mobile workflow, connected through Prisma/Mongoose models, updated during matching and active coordination, and completed with an outcome or expiry. Audit events are retained as hash-chained entries. Temporary capsules store digest references and have issued, redeemed, expired, or revoked states.

### Failure handling

- Invalid startup configuration fails backend startup.
- API failures are converted to application errors by the backend and intercepted by mobile API services.
- External Firebase, email, TURN, and database availability may affect related features.
- Offline mobile operations queue work for later synchronization where supported.
- Watchdog and notification failures are handled locally and logged without invalidating the episode workflow.

---

## 7. Technology Stack

### Technology overview

UNIMESHZK is implemented primarily in TypeScript, with a React Native mobile client, Fastify backend, MongoDB persistence, real-time networking, native Android/iOS projects, and a Vite React landing page.

### Programming languages

| Language | Usage |
|---|---|
| TypeScript | Mobile client, backend, and type-safe application logic |
| JavaScript | Build scripts, Metro/Vite configuration, and generated tooling |
| Java/Kotlin and Swift/Objective-C | Native Android and iOS project areas |
| HTML/CSS | Landing page and documentation |
| Prisma Schema | MongoDB data model definitions |

### Frontend technologies

- React 19
- React Native 0.86
- Expo/React Native Web
- React Navigation
- Zustand
- React Native Reanimated
- React Native Keychain and Biometrics
- Vision Camera and QR Code modules
- Notifee and React Native Firebase
- WebView and React Native WeRTC/Socket.IO clients

### Backend technologies

- Fastify 5
- TypeScript/TSX
- Prisma 6
- Mongoose 9
- Socket.IO 4
- Zod
- Firebase Admin
- TweetNaCl and `jose`
- Brevo HTTP email API

### Database and storage

- MongoDB or MongoDB Atlas
- Prisma MongoDB provider
- Mongoose document models
- React Native AsyncStorage
- React Native Keychain
- Locally queued offline operations

### External integrations

- Firebase Authentication and Firebase Admin
- Google Sign-In
- Firebase Cloud Messaging
- Brevo transactional email
- Google location/maps resources
- TURN/STUN infrastructure
- Cellular SMS and device emergency-number workflows

### Development and build tools

- npm
- Jest
- ESLint and Prettier
- TypeScript Compiler
- Metro
- Expo CLI
- Vite 6
- Gradle
- Xcode and CocoaPods
- Prisma CLI
- GitHub Pages deployment for the landing page

---

## 8. Application Preview

### Interface overview

The mobile interface uses native React Navigation with a bottom tab layout for Dashboard, Safety Hub, Respond, History, and Settings. Native stack screens cover onboarding, request creation, searching, handshake, active episode, feedback, contacts, hazard maps, and timed guards.

### Dashboard and requester module

The dashboard and request-creation screens provide entry points to request assistance and initiate local or emergency workflows.

### Safety and responder module

The Safety Hub exposes a collection of safety tools. The Respond tab presents nearby episodes and the handshake flow for converting discovery into an authorized interaction.

### Responsive behavior

The React Native project includes native Android and iOS workspaces and React Native Web support. Production UI behavior should be verified on the target device classes because native permissions and hardware APIs differ across platforms.

### Non-visual project preview

The public landing page is in `landing-page/`; backend health, REST routes, and WebSocket signaling are available for API testing. Architecture, API, database, privacy, security, and product documents are included in the repository root and `docs/`.

---

## 9. Getting Started

### Prerequisites

- Node.js 22 or newer
- npm
- MongoDB or MongoDB Atlas
- Android Studio and/or Xcode for native builds
- Firebase project credentials for authentication and push notifications
- Valid Ed25519 signing keys for production
- Optional TURN/STUN credentials and Brevo API configuration

### Clone the repository

```bash
git clone https://github.com/TheOrionGD/Unimeshzk.git
cd Unimeshzk
```

### Install dependencies

```bash
npm --prefix backend install
npm --prefix Unimeshzk install
npm --prefix landing-page install
```

### Environment configuration

Create the backend environment file:

```bash
cd backend
cp .env.example .env
```

Required and supported variables include:

| Variable | Requirement |
|---|---|
| `DATABASE_URL` | Required MongoDB connection URL |
| `NODE_ENV` | `development`, `production`, or `test` |
| `PORT` | Backend listening port; defaults to `5000` |
| `JWT_PRIVATE_KEY` | Required for Ed25519 signing in production |
| `JWT_PUBLIC_KEY` | Required in production |
| `FIREBASE_SERVICE_ACCOUNT_KEY` | Firebase Admin service-account JSON in production |
| `BREVO_API_KEY` | Optional Brevo email notifications |
| `SMTP_USER` | Optional validated sender email |

The mobile application may also require Firebase, Google Sign-In, location, camera, notification, and Android/iOS permission configuration.

### Database setup

```bash
cd backend
npm run prisma:generate
npm run prisma:migrate
```

Review `backend/prisma/schema.prisma` and MongoDB indexes before applying migrations to a real deployment.

### Start the development environment

```bash
# Backend
cd backend
npm run dev

# Mobile Metro
cd ../Unimeshzk
npm start

# Android
npm run android

# iOS
npm run ios

# Landing page
cd ../landing-page
npm run dev
```

### Build the application

```bash
cd backend
npm run build

cd ../Unimeshzk
npm run build:android-apk
npm run build:android-bundle

cd ../landing-page
npm run build
```

### Run tests

```bash
npm --prefix Unimeshzk test
npm --prefix backend run test:all
```

### Verify installation

1. Start the backend and confirm health endpoints.
2. Confirm MongoDB connectivity.
3. Start the mobile app and complete onboarding.
4. Grant only the permissions required for the selected workflow.
5. Run the backend and mobile test suites.

### Troubleshooting

- If Prisma cannot connect, verify `DATABASE_URL` and MongoDB replica requirements.
- If native Android/iOS builds fail, use the repository's Gradle/Xcode projects and verify SDK versions.
- If push notifications do not arrive, verify Firebase configuration and device permissions.
- If location or camera features fail, verify physical-device permissions and platform configuration.
- If production startup fails, inspect Zod environment validation errors before retrying.

---

## 10. How to Use

### Initial access

Launch the mobile application and complete splash/onboarding screens. Authentication and device registration are required for episode participation.

### Authentication workflow

1. Open the welcome screen.
2. Choose the supported authentication workflow.
3. Restore or create the hardware/device identity.
4. Continue to the dashboard.

### Main application workflow

1. Choose a Dashboard, Safety Hub, or Respond entry point.
2. Create a request or browse nearby requests.
3. Complete a handshake or QR verification.
4. Enter the active episode.
5. Coordinate with the peer or receive watchdog support.
6. Submit feedback and close the episode.

### Mutual-assistance requests

Create a request with a category and urgency, provide the required context, and allow the backend to expose it to eligible nearby peers. The requester can monitor status and respond to accepted participation.

### Safety operations

Use Emergency Contacts, Government Emergency Numbers, Women Safety, Offline Emergency, Hazard Map, Timed Safety Guard, Fake Call, and other Safety Hub functions according to local need.

### Role-based operations

- Requesters create and close episodes.
- Responders discover episodes and complete handshakes.
- Emergency contacts receive watchdog updates where configured.
- Administrators use protected audit and moderation routes.

### Common usage scenarios

- Everyday stranded-person or local community assistance.
- Timed journey protection.
- Emergency request broadcasting.
- Hazard reporting and map consultation.
- Offline action and SMS fallback.
- Peer-to-peer live-call coordination.

### Ending a session

Complete an active episode, submit feedback or an outcome, revoke or allow expiry of temporary capsules, and stop location or signaling activity when the workflow no longer requires it.

---

## 11. Project Highlights

### Engineering highlights

- Cross-platform React Native implementation with native Android and iOS projects.
- Typed Fastify backend with Zod environment validation.
- MongoDB persistence through Prisma and Mongoose.
- Real-time Socket.IO and WebRTC signaling.
- Hardware-oriented device identity and Ed25519-oriented cryptography.
- Safety-specific watchdog, audit, and offline workflows.

### Important implementation decisions

- The backend is initialized with database, keys, Firebase, HTTP, Socket.IO, and watchdog components.
- Episode, device, capsule, outcome, audit, and profile models separate interaction lifecycle concerns.
- Zustand stores keep mobile state modular.
- Native widgets and mobile permissions are isolated from core navigation and API code.

### Distinctive capabilities

- Short-lived trust capsules.
- Hash-chained audit events.
- Privacy-oriented spatial matching structures.
- Guardian notifications on signal loss.
- Android native widget integration.
- SMS/offline emergency fallbacks.

### Engineering challenges

- Coordinating native, web, and backend behavior.
- Protecting sensitive location and identity data.
- Managing real-time network and WebRTC failures.
- Preventing fraud and luring patterns.
- Keeping mobile and backend test coverage aligned.

### Implementation status summary

The repository contains substantial implemented functionality and documentation. Before public deployment, production secrets, threat modeling, device field testing, moderation procedures, infrastructure, and emergency-response disclaimers require formal verification.

---

## 12. Technical Overview

### Project structure

```text
Unimeshzk/
  android/                 Android native project
  ios/                     iOS native project
  assets/                  Logos, bootsplash, and media
  src/
    components/            Reusable UI components
    navigation/            Stack and bottom-tab navigation
    screens/               Feature screens
    services/              API, signaling, queue, key, and device services
    stores/                Zustand state management
    theme/                 Design tokens
backend/
  prisma/                  MongoDB/Prisma schema and migrations
  src/
    config/                Environment and Firebase configuration
    controllers/           HTTP controllers
    middleware/            Authentication and error middleware
    routes/                REST route definitions
    services/              Risk, key, watchdog, and notification services
    sockets/               Socket.IO implementation
    utils/                 Cryptographic and database utilities
landing-page/              Vite React public website
docs/                      Privacy, architecture, compliance, and release documentation
```

### Module responsibilities

- `Unimeshzk/src/screens`: User workflows.
- `Unimeshzk/src/services`: API, Socket.IO, location, keychain, queues, and device integrations.
- `backend/src/controllers`: Request handling.
- `backend/src/routes`: HTTP endpoints.
- `backend/src/services`: Domain and background services.
- `backend/src/sockets`: Real-time signaling.
- `backend/prisma/schema.prisma`: Persistent data model.

### Internal architecture

React Navigation and Zustand compose the mobile interface. Fastify routes invoke controllers and services; services use Mongoose or Prisma; Socket.IO manages real-time state; background intervals perform watchdog operations.

### Data flow

Mobile input enters API or WebSocket services, passes validation and authentication middleware, reaches domain services or database models, and returns JSON or event responses to the client.

### API interaction

The backend registers health, admin, authentication, device, episode, location, capsule, outcome, profile, and WebRTC routes. Mobile API modules consume these routes with Axios or dedicated network services.

### Database interaction

Prisma and Mongoose operate against MongoDB. Models include devices, episodes, capsules, outcomes, audit logs, and profiles.

### State and processing

Zustand manages mobile state. The backend uses in-process services and intervals; there is no universal distributed queue implementation guaranteed from the repository alone.

### Configuration management

Backend configuration is validated from environment variables with Zod. Mobile configuration is distributed across native projects, React Native configuration, Firebase files, and environment-dependent build settings.

### Important implementation constraints

- MongoDB and external credentials are required for full operation.
- Native permissions must be declared and granted.
- Production signing keys must be kept outside source control.
- TURN/STUN configuration is required for reliable cross-network WebRTC in some environments.
- Field validation is required for safety and proximity behavior.

---

## 13. Security and Reliability

### Authentication

The project includes Firebase-oriented authentication, JWT/JWS signing, device challenges, and Ed25519 key material. Secrets are expected to come from environment variables and native secure storage.

### Authorization

Protected routes use bearer authentication and middleware. Capsules provide episode/device-scoped temporary authorization. Administrative routes are separated from general user routes.

### Input validation

Backend startup configuration uses Zod. Route payloads use controller and middleware validation. Mobile state and API responses should still be treated as untrusted data.

### Secret management

Production signing keys, MongoDB credentials, Firebase service-account JSON, and API keys must not be committed. Keep them in deployment secret managers or protected environment configuration.

### Data protection

The repository includes privacy-oriented spatial structures, digest references, hardware-keystore/keychain integrations, and hash-chained audit events. Exact privacy guarantees require a completed threat model and independent review.

### Error handling

Fastify uses a central error handler and route-specific logging. The mobile API layer intercepts failures and the watchdog logs notification or persistence errors.

### Dependency security

Run dependency auditing and lockfile review regularly. Native patches in `Unimeshzk/patches/` require review whenever dependencies are upgraded.

### Reliability considerations

- Retry and reconnect behavior is required for unstable mobile networks.
- Backend intervals and watchdog state should be made safe under multiple instances.
- External Firebase, email, maps, TURN, and database services are availability dependencies.
- Native and web feature behavior should be tested independently.

### Known limitations

- No formal external security or privacy audit is encoded in the repository.
- Emergency workflows cannot guarantee first responder availability or network coverage.
- Spatial matching accuracy depends on sensor quality and field configuration.
- Production secrets and infrastructure are not included.

---

## 14. Testing and Deployment

### Testing strategy

The repository uses Jest for the React Native/TypeScript client and Node's `tsx --test` runner for backend tests. Tests cover API behavior, authentication, capsules, WebRTC signaling, risk logic, watchdog behavior, stores, components, and SHARP utilities.

### Test inventory

Mobile tests include app rendering, API clients and services, auth and call stores, components, emergency modals, episode state, feed behavior, QR handshakes, keychain operations, SHARP, theme state, and VoIP audio.

Backend tests include all endpoints, capsules, admin authentication, calls, devices, episodes, e2e journeys, harmlessness logic, location watchdog behavior, profile migration, and symmetric verification.

### Execute tests

```bash
npm --prefix Unimeshzk test -- --runInBand
npm --prefix backend run test:all
```

### Build verification

Run backend TypeScript/Prisma build, landing-page Vite build, and native Android or iOS build targets. Use a real or emulated device for native permission, notification, camera, location, and WebRTC checks.

### CI/CD

Check `.github/workflows/` for repository automation if present in the checkout. Build and test commands should remain the source of truth for continuous integration.

### Deployment architecture

A typical deployment separates the public landing page, backend service, MongoDB, Firebase, WebRTC/TURN infrastructure, and mobile app stores. The landing page is configured for GitHub Pages deployment.

### Deployment procedure

1. Configure production environment variables and secrets.
2. Generate Prisma client and apply database migrations.
3. Build and start the backend.
4. Build and sign Android/iOS artifacts.
5. Deploy the landing page build.
6. Configure DNS, TLS, push credentials, TURN/STUN, and email providers.

### Operational verification

- Verify backend health.
- Confirm database reads and writes.
- Test authentication and device registration.
- Test episode creation and handshake.
- Test Socket.IO signaling and WebRTC.
- Trigger a test guardian/watchdog alert.
- Verify privacy and permission disclosures.

### Deployment limitations

The repository does not provide a complete production infrastructure definition or secret-provisioning implementation. Deployments require environment-specific security and resilience review.

---

## 15. Future Improvements

### Planned technical improvements

- Complete formal privacy and threat-model documentation.
- Strengthen distributed watchdog behavior for multi-instance backend deployments.
- Expand integration and end-to-end test coverage.
- Improve offline synchronization conflict handling.
- Add automated dependency and secret scanning.

### Architecture improvements

- Separate the signaling, notification, and watchdog services for independent scaling.
- Define clear service contracts and versioned API schemas.
- Add observability, metrics, tracing, and structured audit dashboards.
- Formalize production infrastructure as code.

### Feature improvements

- Expand language and accessibility support.
- Improve accessibility semantics and assistive-technology testing.
- Add richer moderation and appeal workflows.
- Improve responder availability and consent controls.
- Strengthen location accuracy and field-tested matching.

### Testing improvements

- Add native-device CI.
- Add WebRTC network-failure tests.
- Add privacy-property and cryptographic-vector tests.
- Add database migration tests.
- Add production-like load tests.

### Security improvements

- Complete independent cryptographic and safety audits.
- Add key rotation and revocation procedures.
- Define incident response and emergency-data retention policies.
- Implement formal permission and least-privilege review.
- Add continuous dependency and container scanning.

### Lessons Learned

Safety, privacy, and real-time communication span both software engineering and human-risk disciplines. The repository demonstrates the need to pair cryptographic and network capabilities with accessible consent, transparent limitations, moderation, and careful operational controls.

---

## 16. Skills Demonstrated

### Technical skills

- React Native and React development
- Android and iOS native integration
- TypeScript system design
- Fastify API development
- MongoDB/Prisma/Mongoose modeling
- Socket.IO and WebRTC signaling
- Cryptographic identity and JWT/JWS concepts
- Zustand state management
- Jest and Node test design

### Engineering skills

- Multi-repository monorepo organization
- Cross-platform release engineering
- API and database documentation
- Security-oriented configuration and error handling
- Offline and real-time system design
- Native hardware integration
- Privacy-aware system modeling

### Problem-solving

The codebase addresses sensor drift, untrusted peer discovery, temporary authorization, intermittent networks, live communication, emergency guardianship, and post-event auditability in a single application ecosystem.

### Practical development experience

The repository demonstrates integrating a mobile application with a backend, database, native mobile tooling, authentication providers, push notifications, email, WebRTC, and a public landing page.

---

## 17. Author Profile

### Project author

**TheOrionGD**

The repository is maintained under the TheOrionGD GitHub account and identifies TheOrionGD as the primary repository owner.

### Profiles

- GitHub: [https://github.com/TheOrionGD](https://github.com/TheOrionGD)
- LinkedIn: [https://www.linkedin.com/in/theoriongd/](https://www.linkedin.com/in/theoriongd/)

### Project contribution

The owner account is marked as repository Administrator and project origin, based on the supplied repository-collaborator data.

### Repository contributors

| Contributor | GitHub | Repository access | Invitation status |
|---|---|---|---|
| TheOrionGD | [TheOrionGD](https://github.com/TheOrionGD) | Administrator | Accepted |
| GRISH-SWIZZ | [GRISH-SWIZZ](https://github.com/GRISH-SWIZZ) | Write | Accepted |
| Girijesh26 | [Girijesh26](https://github.com/Girijesh26) | Write | Accepted |
| Gangash12 | [Gangash12](https://github.com/Gangash12) | Write | Pending |

---

## 18. License and Acknowledgements

### License

This project is distributed under the **MIT License**.

See the [LICENSE](LICENSE) file for complete licensing terms.

### Third-party acknowledgements

| Resource | Purpose | Attribution or license |
|---|---|---|
| React and React Native | Mobile and web application framework | MIT |
| Fastify | Backend web framework | MIT |
| Prisma | MongoDB schema and database tooling | Apache-2.0 |
| Mongoose | MongoDB object modeling | MIT |
| Socket.IO | Real-time event transport | MIT |
| TweetNaCl | Cryptographic primitives | Unlicense |
| `jose` | JOSE/JWT signing and verification | MIT |
| Firebase | Authentication and notifications | Google terms of service |

### Assets and references

- Project logos and bootsplash assets stored in `Unimeshzk/assets/`.
- Technical and product specifications in `PRD.md`, `ARCHITECTURE.md`, `DESIGN.md`, `API_DOCUMENTATION.md`, and `DATABASE_SCHEMA.md`.
- Privacy and compliance material in `docs/` and `SECURITY.md`.
- External APIs and SDKs remain subject to their respective provider terms and licenses.

### Final note

UNIMESHZK is an active implementation of a proximity, mutual-assistance, and personal-safety platform. Its source, documentation, and tests provide a substantial foundation, but privacy, safety, and security claims require independent review and real-world verification.

---

<p align="center">
  <sub>Powered by React Native, Fastify, TypeScript, MongoDB, and Socket.IO Â· Developed and maintained by <a href="https://github.com/TheOrionGD">TheOrionGD</a></sub>
</p>

<p align="center">
  <sub>Part of TheOrionGD Product Line Â· UNIMESHZK</sub>
</p>

---

## Academic Course Context

This project was built for the following academic course/milestone:

| Field | Details |
|---|---|
| **Semester** | Academic Project |
| **Course Code** | `MAD` |
| **Course Name** | Mobile Application Development Project |
| **Credits** | N/A |
| **Result / Status** | Completed |

---

## 19. Academic Course Mapping

This project was developed as part of the academic coursework undertaken during the Bachelor of Engineering in Computer Science and Engineering.

| Academic Detail | Information |
|---|---|
| Semester | SEM-7 |
| Course Code | CSB1401 |
| Course Name | Mobile Application Development |
| Project Directory | Unimeshzk |

### Academic Context

Unimeshzk fulfills **Mobile Application Development (`CSB1401`)** by building a cross-platform React Native 0.86 mobile application (with Android/iOS native projects and React Navigation) paired with a Fastify 5 backend, Socket.IO real-time signaling, and MongoDB/Prisma persistence.

### Concepts Applied

- Cross-Platform Mobile UI & Navigation (React Native 0.86 with native stack and bottom-tab navigation)
- Real-Time Mobile Signaling (Socket.IO and WebRTC coordination between nearby peers)
- Privacy-Preserving Proximity Workflows (cryptographic device identity, short-lived trust capsules, and QR handshakes)
