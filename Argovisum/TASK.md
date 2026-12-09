# Development Task Tracking — Argovisum

| Task ID | Module | Description | Priority | Status | Evidence |
|---|---|---|---|---|---|
| TASK-01 | `:app` | Jetpack Compose + Material 3 Spatial Design System | High | Completed & Verified | `Color.kt`, `Theme.kt`, `Type.kt` |
| TASK-02 | `:app` | ARCore / SceneView 3D Visualizer | High | Implemented (Device Unverified) | `ARVisualizerScreen.kt`, `ArAssetLoader.kt`, `3d_assets.json` |
| TASK-03 | `:app` | Code Tracer, Comparison, Formula Overlay, Sandbox, Diagnostics | High | Implemented | `presentation/visualizer/*` |
| TASK-04 | `:app` | Room Local Database & WorkManager Sync | High | Implemented | `AppDatabase.kt`, `SessionSyncWorker.kt`, `SyncManager.kt` |
| TASK-05 | `:app` | Retrofit API Services & Mock Repositories | High | Implemented | `data/remote/api/*`, `data/repository/Mock*` |
| TASK-06 | `server/` | Express REST API & Mongoose Models | High | Implemented | `server.js`, `models/*`, `routes/*` |
| TASK-07 | `server/` | Database Seeder & Connection Check | Medium | Implemented | `server/seed.js`, `server/test-db.js` |
| TASK-08 | `landing-page/` | Interactive Conceptual Landing Page | Low | Implemented | `landing-page/index.html`, `styles.css`, `app.js` |
| TASK-09 | `server/` | Google & GitHub OAuth Token Exchange | Medium | Partially Implemented (Skeleton) | `server/routes/auth.js` (`YOUR_CLIENT_ID`) |
| TASK-10 | `server/` | Leaderboard `timeRange` & `domain` Filtering | Low | Pending / Proposed | `server/routes/leaderboard.js` |
| TASK-11 | `server/` | Fix `dotenv` path (`./Android` -> `.env`) | High | Pending | `server/server.js` line 1 |
| TASK-12 | `:app` & `server/` | Comprehensive Unit & Integration Test Suite | Medium | Pending | Only template tests exist |
