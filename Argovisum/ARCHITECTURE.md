# System Architecture — Argovisum

## 1. Architecture Style

Argovisum follows a **Client–Server + Offline-First Mobile Architecture**:
- **Android Client (`:app`)**: MVVM + Repository pattern with Hilt DI, Room local SQLite cache, WorkManager background sync, and Retrofit/OkHttp REST client.
- **KMP Shared Module (`:shared`)**: Platform abstraction (`Platform.kt`) targeting Android and iOS.
- **Backend (`server/`)**: Stateless Node.js/Express REST API backed by MongoDB (Mongoose ODM) with JWT authentication.

## 2. System Diagram

```mermaid
flowchart TB
    subgraph AndroidClient["Android Client (:app)"]
        UI[Jetpack Compose Screens]
        VM[Hilt ViewModels]
        Engine[AlgorithmEngine]
        Repo[Repositories / Mock Repositories]
        Room[(Room AppDatabase)]
        Worker[WorkManager SessionSyncWorker]
        Retrofit[Retrofit + OkHttp + TokenManager]
    end

    subgraph Backend["Node.js Backend (server/)"]
        Express[Express.js :5000]
        JWT[authMiddleware]
        Routes[auth, algorithms, quizzes, user, leaderboard]
        Mongoose[Mongoose ODM]
        Mongo[(MongoDB)]
    end

    UI --> VM
    VM --> Engine
    VM --> Repo
    Repo --> Room
    Repo --> Retrofit
    Room --> Worker
    Worker --> Retrofit
    Retrofit -->|REST JSON + Bearer JWT| Express
    Express --> JWT
    JWT --> Routes
    Routes --> Mongoose
    Mongoose --> Mongo
```

## 3. Security & Error Boundaries

- **Authentication**: `authMiddleware` (`server/middleware/auth.js`) verifies `Authorization: Bearer <token>` using `process.env.JWT_SECRET`.
- **Error Handling**: Express routes return `400` (validation/credentials), `401` (missing/invalid JWT), `404` (resource not found), and `500` (`Server error`).
