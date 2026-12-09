# Contributing to Enticlinx

> **Related Documentation:** [README](Readme.md) · [Code of Conduct](CODE_OF_CONDUCT.md) · [Tech Stack](TECH_STACK.md)

Thank you for your interest in contributing to **Enticlinx**!

## 1. Prerequisites

- **Node.js** `>= 20` and **npm** `>= 10` (`frontend/package.json`)
- **Python** `3.10+`
- **MongoDB** (local instance or MongoDB Atlas URI)

## 2. Development Setup

1. Fork and clone the repository:
   ```bash
   git clone https://github.com/TheOrionGD/Enticlinx.git
   cd Enticlinx
   ```
2. Copy `.env.example` to `.env` and configure local credentials.
3. Install frontend dependencies:
   ```bash
   cd frontend && npm install && cd ..
   ```
4. Start the system on Windows using `.\start_system.bat` or run backend/frontend servers individually.

## 3. Testing & Code Quality

Before submitting a pull request, ensure all relevant checks pass:

- **Backend tests:** `pytest` (configured in `backend/pyproject.toml` and `pytest.ini`)
- **Frontend typecheck:** `cd frontend && npm run lint` (`tsc --noEmit`)
- **Frontend unit tests:** `cd frontend && npm run test:run` (`vitest run`)
- **Frontend E2E tests:** `cd frontend && npm run test:e2e` (`playwright test`)

## 4. Pull Request Process

1. Create a feature branch from `main` (e.g., `feat/icd-search-improvement` or `fix/auth-middleware`).
2. Keep commits focused and descriptive.
3. Never commit `.env` files, real API keys, or secrets.
4. Update relevant documentation if you change APIs, schemas, or workflows.
