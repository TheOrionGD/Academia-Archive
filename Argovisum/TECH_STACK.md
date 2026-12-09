# Technology Stack — Argovisum

## 1. Android Client (`:app`)

| Category | Technology | Version | Usage |
|---|---|---|---|
| Language | Kotlin | `2.2.10` | Primary application language |
| Build Plugin | Android Gradle Plugin (AGP) | `9.2.1` | `compileSdk = 37`, `minSdk = 25`, `targetSdk = 37` |
| UI | Jetpack Compose BOM | `2026.02.01` | Material 3, UI, Graphics, Tooling |
| Navigation | Navigation Compose | `2.8.5` | Screen routing |
| DI | Hilt (`hilt-android`) | `2.59.2` | Dependency injection with KSP `2.3.6` |
| Local DB | Room (`room-runtime`, `room-ktx`) | `2.7.2` | Offline SQLite persistence (`AppDatabase`) |
| Networking | Retrofit / OkHttp | `2.9.0` / `4.12.0` | REST API client + Gson + logging interceptor |
| AR / 3D | SceneView (`arsceneview`) | `2.2.1` | ARCore 3D visualization |
| Background | WorkManager (`work-runtime-ktx`) | `2.9.0` | Background session sync (`SessionSyncWorker`) |

## 2. Shared Module (`:shared`)

- **Kotlin Multiplatform**: `2.2.10` (`android`, `iosX64`, `iosArm64`, `iosSimulatorArm64`).
- **Testing**: `kotlin-test` (`2.2.10`), `androidx.test:runner` (`1.5.2`), `androidx.test:core` (`1.5.0`).

## 3. Backend Server (`server/`)

| Category | Technology | Version | Usage |
|---|---|---|---|
| Runtime | Node.js + Express | `^4.19.2` | REST API server (`server/server.js`) |
| Database | MongoDB + Mongoose | `^8.4.1` | NoSQL ODM (6 models) |
| Auth | `jsonwebtoken` + `bcryptjs` | `^9.0.2` / `^2.4.3` | JWT (30d) & password hashing |
| Middleware | `cors`, `morgan`, `dotenv` | `^2.8.5`, `^1.10.0`, `^16.4.5` | CORS, HTTP logging, env config |
| Utilities | `pptxgenjs` | `^4.0.1` | PowerPoint generation dependency |
| Dev Tools | `nodemon` | `^3.1.4` | Development auto-reload (`npm run dev`) |

## 4. Landing Page (`landing-page/`)

- Static **HTML5**, **CSS3**, and **Vanilla JavaScript** (`index.html`, `styles.css`, `app.js`).
