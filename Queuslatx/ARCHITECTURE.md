# System Architecture — Queuslatx

## 1. Architecture Overview

Queuslatx follows a **modular procedural architecture** in C, separating CLI orchestration, seat inventory management, waitlist queue management, and file I/O into distinct `.c`/`.h` pairs.

```mermaid
flowchart LR
    Main["src/main.c (CLI & Dispatch)"] --> Seat["src/seat.c (SeatList)"]
    Main --> Queue["src/queue.c (BookingQueue)"]
    Main --> FileIO["src/file_io.c (Persistence & CSV)"]
    Queue -->|"calls bookSeat()"| Seat
    FileIO -->|"reads/writes"| Seat
    FileIO -->|"reads/writes"| Queue

    style Main fill:#414A4C,stroke:#C9A227,color:#FFFFFF
    style Seat fill:#414A4C,stroke:#C0C0C0,color:#FFFFFF
    style Queue fill:#414A4C,stroke:#C0C0C0,color:#FFFFFF
    style FileIO fill:#414A4C,stroke:#D4AF77,color:#FFFFFF
```

## 2. Module Responsibilities

| Module | Files | Responsibility |
|---|---|---|
| **CLI Entry** | `src/main.c` | Startup, initial setup prompt, 11-option menu loop, cleanup on exit |
| **Seat Management** | `src/seat.h`, `src/seat.c` | `SeatList` linked list, booking, cancellation, editing, search, stats, add/remove |
| **Waitlist Queue** | `src/queue.h`, `src/queue.c` | `BookingQueue` VIP-prioritized FIFO queue, `processBookingQueue()` |
| **File I/O** | `src/file_io.h`, `src/file_io.c` | `saveData()`, `loadData()` for `.dat` files; `exportToCSV()` |

## 3. Data Flow

1. **Startup:** `main()` calls `loadData()` to populate `SeatList` and `BookingQueue` from `bookings.dat` and `waitlist.dat`.
2. **Runtime:** User actions mutate `SeatList` and `BookingQueue` in heap memory.
3. **Shutdown:** Option `6` calls `saveData()`, `freeSeatList()`, `freeQueue()`, and `exit(0)`.

## 4. Known Architectural Limitations

- Single-process, single-user in-memory state; no concurrent access or locking.
- `queue.c` depends directly on `seat.h` for `processBookingQueue()`.
