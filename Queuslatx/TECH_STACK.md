# Technology Stack Documentation — Queuslatx

## 1. Overview

Queuslatx is built in pure **C** with zero third-party runtime dependencies.

| Category | Technology | Version / Notes | Purpose |
|---|---|---|---|
| **Language** | C | Compiled with `gcc` | Core application logic |
| **Build System** | GNU Make | `Makefile` | Compiles `src/*.c` into `waiting_list` |
| **Compiler Flags** | `-Wall -Wextra -g` | Defined in `Makefile` | Warnings and debug symbols |
| **Standard Library** | `stdio.h`, `stdlib.h`, `string.h`, `stdbool.h` | System C library | I/O, `malloc`/`free`, string ops, booleans |
| **Persistence** | Flat `.dat` files | `bookings.dat`, `waitlist.dat` | Local state storage |
| **Reporting** | CSV | User-specified `.csv` | Tabular data export |

## 2. Configured vs. Planned Tooling

- **Configured:** `gcc -Wall -Wextra -g` in [Makefile](Makefile).
- **Planned (not yet implemented):** `-std=c11 -Wpedantic -Werror`, AddressSanitizer/UBSan targets, and automated test targets (documented in [IMPLEMENTATION_PLAN.txt](IMPLEMENTATION_PLAN.txt)).

## 3. External APIs and Integrations

None. Queuslatx operates entirely offline on local files.
