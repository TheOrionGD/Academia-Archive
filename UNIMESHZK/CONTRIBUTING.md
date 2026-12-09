# Contributing to UNIMESHZK

## Prerequisites

- Git
- Node.js 22 or newer
- npm
- MongoDB or MongoDB Atlas
- Android Studio and/or Xcode for native builds
- Environment values from [.env.example](.env.example)

Review [README](README.md), [Architecture](ARCHITECTURE.md), [Technology Stack](TECH_STACK.md), and [Code of Conduct](CODE_OF_CONDUCT.md) before proposing changes.

## Development setup

```bash
git clone https://github.com/TheOrionGD/Unimeshzk.git
cd Unimeshzk
npm --prefix backend install
npm --prefix Unimeshzk install
npm --prefix landing-page install
```

Backend:

```bash
cd backend
cp ../.env.example .env
npm run dev
npm run build
npm run test:all
npm run lint
```

Mobile:

```bash
cd Unimeshzk
npm start
npm test -- --runInBand
npm run lint
```

Landing page:

```bash
cd landing-page
npm run dev
npm run build
```

Do not use placeholder or test credentials in public deployments.

## Repository workflow

1. Create a branch from the repository's current default branch.
2. Keep changes scoped to a feature, bug, or documentation issue.
3. Update source and all directly related documents.
4. Run the smallest relevant test and build.
5. Open a Pull Request with implementation, verification, and limitations.

The repository does not define a mandatory branch naming convention. Use descriptive branch names such as `fix/watchdog-notifications` or `docs/api-reference`.

## Coding standards

- TypeScript is the primary source language.
- Follow existing formatting and module patterns.
- Add Zod validation for new externally submitted input.
- Do not commit private keys or credentials.
- Preserve the silver/gold and project UI palette when modifying supported documentation or diagrams.
- Update [API Documentation](API_DOCUMENTATION.md) for route changes.
- Update [Database Schema](DATABASE_SCHEMA.md) for model changes.
- Update [.env.example](.env.example) only for variables actually read from source.

## Commit conventions

No formal commit-message standard is enforced in source. Use clear imperative subjects and include a short issue/behavior summary. Existing Git history includes conventional-style release and chore subjects.

## Issue reporting

Include:
- Expected behavior.
- Actual behavior.
- Platform/device/environment.
- Reproduction steps.
- Relevant logs with secrets removed.
- Screenshots or recordings when UI behavior is involved.

For suspected vulnerabilities, follow [Security Policy](SECURITY.md) instead of opening a public issue.

## Pull requests

Before submission:
- Run relevant tests.
- Run backend/mobile lint or build commands.
- Document external configuration added or changed.
- Mark unverified integrations clearly.
- Avoid claiming a native or production test when only source/tests were added.
- Review database migration and privacy implications.

## Documentation requirements

Documentation changes must use relative links and preserve implementation status distinctions:
- **Implemented**
- **Configured**
- **Unverified**
- **Planned**

Do not add commands or integrations that cannot be verified in repository source.
