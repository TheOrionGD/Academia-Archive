# Contributing to Worldekov Ecosphere

Contributions should improve the implementation without overstating prototype behavior. Start with the [README](README.md), [PRD](PRD.md), [Architecture](ARCHITECTURE.md), [API reference](API_DOCUMENTATION.md), and [Security Policy](SECURITY.md).

## Prerequisites

- Node.js 20 LTS recommended for the active Next.js client.
- Java 17 for the Spring Boot gateway.
- Python 3.11 for the FastAPI gateway.
- MongoDB only for database-backed development.
- Tesseract executable for the FastAPI OCR endpoint.

See [TECH_STACK.md](TECH_STACK.md) and [.env.example](.env.example) for component details and safe configuration names.

## Development setup

Install and run the active web client:

```bash
cd WorldekovCLIENT
npm ci
npm run dev
```

Run the Spring gateway in a separate terminal:

```bash
cd WorldekovServices/sb-gateway
./mvnw spring-boot:run
```

On Windows, use `.\mvnw.cmd spring-boot:run`.

Run the ML gateway with Python 3.11:

```bash
cd WorldekovServices/ml-gateway
python -m venv .venv
python -m pip install -r requirements.txt
python -m pip install pandas numpy
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The explicit pandas/numpy install accounts for imports not declared directly in the current Python dependency files. Do not treat this workaround as a substitute for fixing the manifests.

Configure local environment files per service. Never commit `.env`, `.env.local`, credentials, keys, certificates, or production database values. The client seed endpoint is destructive by default; only use it with a disposable database.

## Repository workflow

The repository does not define a branch naming convention, commit-message format, pull-request template, or required reviewer count. Use a short descriptive branch name and focused commits; do not imply that these are enforced repository rules.

For a change:

1. Check current worktree changes and avoid overwriting unrelated edits.
2. Keep the change scoped and update directly related documentation.
3. Add or update tests for behavioral changes.
4. Describe changed behavior, configuration, migration/data effects, and known limitations in the pull request.

## Coding and documentation expectations

- Follow the existing language/framework conventions and type checks.
- Keep secrets out of source, logs, screenshots, and examples.
- Distinguish seeded, simulated, fallback, and externally sourced data.
- Document API methods, paths, request/response shapes, and auth changes in [API_DOCUMENTATION.md](API_DOCUMENTATION.md).
- Update [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md) when persisted entities or collections change.
- Update [PRD.md](PRD.md), [USER_FLOW.md](USER_FLOW.md), and [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) when user-visible requirements change.
- Keep the silver/gold documentation palette in diagrams; do not describe it as the app's runtime palette.

## Checks

The active client declares:

```bash
cd WorldekovCLIENT
npm run lint
npm run audit:contrast
npm run build
```

The Spring gateway declares:

```bash
cd WorldekovServices/sb-gateway
./mvnw test
./mvnw package
```

No client, Java, or Python test files were found in the current source tree. Java/Python test dependencies do not mean tests exist or pass. No tests/builds are claimed by this guide. A change that adds tests should include the corresponding test command and results in its pull request.

## Issues and pull requests

Use the repository's GitHub issues for reproducible bugs and feature proposals. Include the affected component, runtime versions, minimal reproduction steps, expected/actual behavior, and relevant logs with secrets removed. Do not publish security vulnerability details in a public issue; follow [SECURITY.md](SECURITY.md).

Related policies: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) and [SECURITY.md](SECURITY.md).
