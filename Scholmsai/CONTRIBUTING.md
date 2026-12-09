# Contributing to Scholmsai

## Prerequisites

- Node.js
- npm
- Optional MongoDB
- Optional Gemini API key for AI feature testing

Read [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before contributing.

## Setup

```bash
git clone https://github.com/TheOrionGD/Scholmsai.git
cd Scholmsai
npm install
cp .env.example .env
npm run dev
```

For Windows PowerShell, use `Copy-Item .env.example .env` if `cp` is unavailable.

The API can be started separately:

```bash
node server/server.js
```

## Repository workflow

1. Create a focused branch from the current default branch.
2. Preserve existing user or repository changes.
3. Make source changes and update directly related documentation.
4. Run `npm run build`.
5. Open a pull request with a clear summary and verification notes.

A branch-naming convention is not defined in repository configuration. Use descriptive names such as `feature/voice-tutor-error-state` or `fix/course-progress-fallback`.

## Coding standards

- Use existing TypeScript and React component patterns.
- Keep shared data structures in [types.ts](types.ts).
- Keep API fallback behavior in [services/dataService.ts](services/dataService.ts).
- Keep Gemini integrations in [services/geminiService.ts](services/geminiService.ts) and [services/liveService.ts](services/liveService.ts).
- Do not commit credentials or production data.

No ESLint or Prettier configuration is currently present.

## Commit conventions

No formal commit convention is enforced. Prefer concise imperative messages such as:

```text
fix: preserve course bookmarks during offline updates
docs: document progress API
feat: add course search empty state
```

## Issue and feature reports

Include reproduction steps, environment details, expected behavior, actual behavior, relevant browser logs, and API health status.

## Pull requests

Pull requests should:

- Address one focused change.
- Note implementation status accurately.
- Include build verification or explain why it could not run.
- Update [README.md](README.md) and relevant documents under [docs](README.md) when behavior changes.
- Avoid introducing security claims without verification.

## Testing

No test command is configured. Add tests only with an appropriate test runner and update this file after the runner is added.
