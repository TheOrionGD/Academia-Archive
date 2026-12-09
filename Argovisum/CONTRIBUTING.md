# Contributing to Argovisum

Thank you for your interest in contributing to **Argovisum**!

## Prerequisites

- **Android**: Android Studio supporting AGP `9.2.1`, Kotlin `2.2.10`, JDK 11+, Android SDK 37.
- **Backend**: Node.js (v18+), npm, and MongoDB.

## Local Setup

1. Clone the repository: `git clone https://github.com/TheOrionGD/Argovisum.git`
2. Backend setup:
   ```bash
   cd server
   npm install
   npm run seed
   npm run dev
   ```
3. Android unit tests:
   ```bash
   ./gradlew testDebugUnitTest
   ```
   (On Windows: `.\gradlew.bat testDebugUnitTest`)

## Pull Request Workflow

- Fork the repository and create a feature branch from `main`.
- Keep changes scoped and do not commit `.env`, `local.properties`, or credentials.
- Verify that Android builds and backend scripts run cleanly before opening a Pull Request.
