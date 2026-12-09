# Security Policy — Queuslatx

## Supported Versions

Queuslatx is currently an active prototype on the `main` branch with no formal versioned releases.

## Security Architecture & Implemented Controls

- **Local-Only Execution:** Queuslatx runs as a local CLI binary with no network listeners, web endpoints, or external APIs.
- **No Secrets Required:** No API keys, tokens, or credentials are used (see [.env.example](.env.example)).
- **Bounded String Copies (Partial):** `bookSeat()`, `editBooking()`, and `createQueueNode()` use `strncpy(..., 49)` with explicit null termination.

## Known Security & Reliability Limitations

- `loadData()` in `src/file_io.c` uses `strtok()` and `strcpy()` on `.dat` lines, which is unsafe for malformed files or passenger names containing commas.
- `scanf()` calls in `src/main.c` do not uniformly validate all inputs.
- These items are tracked for remediation in [IMPLEMENTATION_PLAN.txt](IMPLEMENTATION_PLAN.txt).

## Reporting a Vulnerability

If you discover a security or memory-safety issue, please report it responsibly by opening an issue or contacting the maintainer via [GitHub](https://github.com/TheOrionGD).
