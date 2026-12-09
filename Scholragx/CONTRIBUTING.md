# Contributing — Scholragx

## Prerequisites

- Git
- No repository-pinned Python version
- No repository-pinned Node.js version
- MongoDB for application metadata
- Redis only if Redis-dependent work is being tested
- Poppler/Tesseract only for OCR fallback

## Repository setup

```powershell
git clone https://github.com/TheOrionGD/Scholragx.git
cd Scholragx
```

Copy the environment template:

```powershell
copy .env.example backend\.env
```

Do not commit `.env` or real credentials.

## Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 2022
```

Tests:

```powershell
cd backend
pytest
```

## Frontend

```powershell
cd frontend
npm install
npm run dev
npm run lint
npm run build
```

## Repository workflow

1. Create a focused branch from the current default branch.
2. Keep changes limited to one feature or defect.
3. Update directly affected documentation.
4. Add or update tests for behavior changes.
5. Run the smallest relevant backend/frontend checks.
6. Open a pull request with evidence and limitations.

## Coding conventions

- Python: follow nearby FastAPI/Pydantic patterns and async APIs.
- TypeScript: preserve existing route and component structure.
- Do not add hard-coded secrets or workstation paths.
- Do not describe fallback content as verified AI output.
- Use relative Markdown links between repository documentation.

## Commit conventions

Use concise imperative subjects, for example:

```text
Fix document session filtering
Add semantic search pagination tests
Update API route documentation
```

## Pull request requirements

- Summary of source changes.
- Test commands and results.
- External services required for validation.
- Documentation impact.
- Any known incomplete or unverified behavior.

## Reporting issues

Use the repository issue tracker. Include:

- Expected behavior.
- Actual behavior.
- Steps to reproduce.
- Relevant logs with secrets removed.
- Frontend/backend versions and operating system.

For security issues, follow [SECURITY.md](SECURITY.md).
