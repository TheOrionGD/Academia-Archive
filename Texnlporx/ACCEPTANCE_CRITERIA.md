# Acceptance Criteria — Texnlporx

Status meanings: **Implemented** means source for the behavior exists; **Partially implemented** means a limited/fallback/demonstration version exists; **Unverified** means the criterion has not been executed or observed in this documentation task; **Not implemented** means no corresponding application feature was found. No automated tests were run for this documentation update.

| ID / feature | Preconditions | Acceptance criteria and scenarios | Current status |
|---|---|---|---|
| AC-01 String analysis | Dependencies installed; input is a string. | Positive: `analyze_text` returns an `AnalysisResult` with original text and processor-populated fields. Negative: non-string input raises `TypeError`. Edge: empty string returns a result or a documented dependency-related processor error; verify in runtime. | Implemented in source; runtime unverified. |
| AC-02 Configuration | Caller supplies `NLPConfig`. | Positive: custom keyword count/strategy, summary sentence count, topic settings, preprocessing, n-grams, and cache settings are honored by relevant processors. Edge: unsupported keyword strategy takes the frequency branch; validate behavior. | Fields and processor usage implemented; runtime unverified. |
| AC-03 File loading | Path exists and file is readable. | Positive: TXT, CSV, JSON, and PDF inputs produce text; CSV/JSON selection can use `text_column`. Negative: missing file raises `FileNotFoundError`; parse/read failure raises `FileLoadError`. Edge: unknown extension is treated as text. | Implemented in source; format coverage unverified. |
| AC-04 CLI | Python dependencies are available. | Positive: non-empty input runs and prints analysis sections. Negative: whitespace-only input prints the empty-input message and exits. | Implemented in `main.py`; interactive behavior unverified. |
| AC-05 Browser simulation | Open `web_gui/index.html` in a browser with JavaScript enabled. | Positive: Enter submits non-empty text and displays simulation output. Limitation criterion: output is visibly illustrative/static and must not be presented as computed Python results. | Partially implemented; browser behavior unverified. |
| AC-06 Test suite | Install requirements and run `python -m pytest tests/`. | All three existing test modules complete successfully; retain actual test output when verified. | Test files exist; result unverified (not run). |
| AC-07 Persistence/auth | None. | Do not expose or claim database persistence, account flows, roles, or authentication unless implemented and tested. | Not implemented in inspected source. |
| AC-08 HTTP API | None. | Do not claim HTTP endpoints, status codes, remote auth, or rate limits. | Not implemented in inspected source. |
| AC-09 Documentation parity | Source/documents available. | Package/API/config names, files, dependencies, and implementation status agree across [API_DOCUMENTATION.md](API_DOCUMENTATION.md), [TECH_STACK.md](TECH_STACK.md), [ARCHITECTURE.md](ARCHITECTURE.md), and [README.md](README.md). | Cross-document consistency checked against source; runtime behavior remains unverified. |

Role and permission scenarios are not applicable because the codebase has no role model.

Related: [Tasks](TASK.md) · [API](API_DOCUMENTATION.md) · [User flows](USER_FLOW.md) · [Contributing](CONTRIBUTING.md)
