# Development Task Tracking — Queuslatx

## 1. Completed Tasks

- [x] Core CLI menu loop (`src/main.c`) with 11 operations.
- [x] Singly linked-list seat management (`src/seat.c`, `src/seat.h`).
- [x] VIP-prioritized FIFO waiting list (`src/queue.c`, `src/queue.h`).
- [x] Flat-file persistence (`saveData`, `loadData`) and CSV export (`exportToCSV`) (`src/file_io.c`).
- [x] Basic `Makefile` build configuration.

## 2. Pending / Planned Tasks (from `IMPLEMENTATION_PLAN.txt`)

| Priority | Task | Target File(s) | Status |
|---|---|---|---|
| High | Centralize CLI input helpers (`readInt`, `readLine`, `readChoice`) | `src/main.c` | Pending |
| High | Replace comma-delimited `strtok()` `.dat` format with versioned/safe format & atomic save | `src/file_io.c` | Pending |
| Medium | Add RFC-style CSV escaping for commas, quotes, newlines | `src/file_io.c` | Pending |
| Medium | Remove temporary `enqueueBooking()` output during `processBookingQueue()` | `src/queue.c` | Pending |
| Medium | Replace `exit(1)` on `malloc()` failure with error return values | `src/seat.c`, `src/queue.c` | Pending |
| Low | Upgrade `Makefile` to `-std=c11 -Wall -Wextra -Wpedantic -Werror` + sanitizers + tests | `Makefile` | Pending |

## 3. Known Bugs and Technical Debt

- **Comma in Passenger Name:** Breaks `strtok(line, ",")` parsing in `loadData()`.
- **Unchecked `scanf()` in Sub-paths:** Some `scanf()` calls do not check return values.
- **No Automated Tests:** All verification is currently manual.
