# Contributing Guidelines — Cableronx

Thank you for your interest in contributing to the **Cableronx** product showcase repository.

> **Note:** This repository is a **showcase** for a **patent-applied** product, not the full hardware or embedded software.

## Development Setup

```bash
git clone https://github.com/TheOrionGD/Cableronx.git
cd Cableronx
npm install
npm run dev
```

## Verification Commands

- **Lint:** `npm run lint` (ESLint 9, configured in `eslint.config.js`)
- **Build:** `npm run build` (Vite 8 production build)

## Pull Request Guidelines

1. Keep changes focused on the showcase web application.
2. Ensure `npm run lint` and `npm run build` pass before opening a pull request.
3. Update relevant documentation (`README.md`, `TASK.md`, etc.) if you add or modify features.
