# Contributing to Walmerklx

> Repository setup: [README.md](README.md), [TECH_STACK.md](TECH_STACK.md), [TASK.md](TASK.md), and [SECURITY.md](SECURITY.md).

## 1. Prerequisites

- Windows for the repository's verified launch and packaging scripts.
- Python 3.11–3.13.
- Node.js and npm.
- Git.
- Optional provider credentials for live Gemini/Groq workflows.
- Optional MongoDB/SPIFFE infrastructure only for those integrations.

## 2. Development setup

Create the Python environment used by the launchers:

```powershell
py -3.11 -m venv walmerklx_system\ADK_Playground\.venv
.\walmerklx_system\ADK_Playground\.venv\Scripts\python.exe -m pip install --upgrade pip
.\walmerklx_system\ADK_Playground\.venv\Scripts\python.exe -m pip install -r walmerklx_system\Mesh\requirements.txt
.\walmerklx_system\ADK_Playground\.venv\Scripts\python.exe -m pip install -e walmerklx_system\ADK_Playground
```

Install the desktop dependencies:

```powershell
cd SOFTWARES\WalmerklxClient
npm ci
cd ..\..
```

Copy environment templates only if needed:

```powershell
Copy-Item .env.example .env
Copy-Item walmerklx_system\ADK_Playground\.env.example walmerklx_system\ADK_Playground\.env
```

Never commit real credentials.

## 3. Local workflow

Use:

```powershell
.\run_local.ps1
```

For the unified launcher:

```powershell
.\start_ecosystem.ps1
```

The desktop development workflow is:

```powershell
cd SOFTWARES\WalmerklxClient
npm run dev:desktop
```

## 4. Repository workflow

- Use a topic branch when proposing a change.
- No enforced branch naming convention was detected.
- Keep changes scoped to a feature or defect.
- Update directly related documentation and cross-links.
- Do not add runtime mock or fake operational data.
- Do not expose secrets or private certificates.

## 5. Coding standards

- Python: preserve existing module boundaries and FastAPI/Pydantic patterns.
- TypeScript: preserve strict Electron/React types and the preload API boundary.
- Electron: do not expose raw `ipcRenderer`, enable Node integration or weaken CSP.
- UI: preserve the dark/light token system and explicit degradation states.
- Tests: use existing pytest and Node test locations.

## 6. Commit conventions

No repository-specific commit convention or conventional-commit check is detected. Use a concise imperative subject and explain the substantive change in the body.

For commits created through this Copilot environment, include:

```text
Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>
```

## 7. Issue reporting

Include:

- Reproduction steps.
- Exact command and environment.
- Logs with secrets removed.
- Expected and observed behavior.
- Python/Node/Electron versions.
- Whether Mesh, ADK or desktop behavior is affected.

## 8. Feature proposals

Update [PRD.md](PRD.md) or [ARCHITECTURE.md](ARCHITECTURE.md) with:

- Problem and target user.
- Scope and implementation status.
- API or database changes.
- Security and failure considerations.
- Verification plan.

Do not claim a feature is implemented until code and tests evidence it.

## 9. Pull request requirements

- Focused diff with no unrelated changes.
- Updated cross-linked documentation.
- Tests for introduced behavior.
- Electron security unchanged or strengthened.
- No fabricated runtime data or credentials.
- Verification commands and results recorded.

## 10. Testing

Desktop:

```powershell
cd SOFTWARES\WalmerklxClient
npm test
npm run build
npm run lint
```

Python:

```powershell
python walmerklx_system\scripts\verify_system.py
& .\walmerklx_system\ADK_Playground\.venv\Scripts\python.exe -m pytest walmerklx_system\Mesh\tests -v
& .\walmerklx_system\ADK_Playground\.venv\Scripts\python.exe -m pytest walmerklx_system\ADK_Playground\tests -v
```

## 11. Code review expectations

Review for:

- Source-of-truth consistency.
- Security boundaries and secret handling.
- API/request/response correctness.
- SQLite/MongoDB assumptions.
- Electron privilege separation.
- UI degradation behavior.
- Documentation accuracy.
