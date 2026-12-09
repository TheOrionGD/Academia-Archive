# Product Requirements Document (PRD) — Queuslatx

## 1. Product Overview and Vision

Queuslatx is a lightweight, terminal-based seat booking and priority waiting list management system written in C. It enables operators to manage dynamic seat inventories, book or cancel reservations, prioritize VIP passengers on a waiting list, persist state locally, and export reports to CSV.

## 2. Problem Statement and Objectives

- **Problem:** Managing seat reservations when demand exceeds capacity requires tracking occupancy, handling cancellations, and fairly promoting waitlisted passengers—especially VIPs—without losing state between sessions.
- **Objectives:**
  1. Provide a fast, zero-dependency CLI tool for seat and waitlist management.
  2. Support VIP-prioritized FIFO waitlist processing.
  3. Persist seat and waitlist data to local `.dat` files (`bookings.dat`, `waitlist.dat`).
  4. Export booking and waitlist records to `.csv` for external reporting.

## 3. Target Users and User Personas

| Persona | Goal | Key Features Used |
|---|---|---|
| **Venue / Event Operator** | Manage bookings, cancellations, and seat counts | Book, Cancel, Edit, Manage Seats, Display Chart |
| **VIP Coordinator** | Ensure VIP passengers are prioritized on waitlists | VIP flag (`1`/`0`) in Booking & Waitlist |
| **C / Systems Developer** | Study or extend linked-list & queue patterns in C | Modular `seat.c`, `queue.c`, `file_io.c` |

## 4. Functional Requirements

| ID | Requirement | Status |
|---|---|---|
| FR-01 | Initialize seat list with user-defined count (default `10` on invalid input) | Implemented (`src/main.c`, `src/seat.c`) |
| FR-02 | Check availability of a specific seat | Implemented (`isSeatAvailable`) |
| FR-03 | Book a specific seat or enqueue to waitlist if occupied | Implemented (`bookSeat`, `enqueueBooking`) |
| FR-04 | Cancel a booking and automatically process waitlist | Implemented (`cancelBooking`, `processBookingQueue`) |
| FR-05 | Edit passenger name for an existing booking | Implemented (`editBooking`) |
| FR-06 | Display full seating chart | Implemented (`displaySeatingChart`) |
| FR-07 | Dynamically add or remove seats | Implemented (`addSeats`, `removeSeats`) |
| FR-08 | Search passengers by name and view occupancy statistics | Implemented (`searchPassenger`, `reportBookingStats`) |
| FR-09 | View current waitlist | Implemented (`displayWaitlist`) |
| FR-10 | Auto-assign next available seat | Implemented (`getNextAvailableSeat`) |
| FR-11 | Save/load state to `.dat` files and export to `.csv` | Implemented (`src/file_io.c`) |

## 5. Non-Functional Requirements

- **Portability:** Standard C compiled with GCC (`Makefile`).
- **Zero External Dependencies:** Uses only C Standard Library (`stdio.h`, `stdlib.h`, `string.h`, `stdbool.h`).
- **Memory Management:** Explicit `freeSeatList()` and `freeQueue()` on exit (`Save & Exit`).

## 6. Product Scope and Limitations

- **In Scope:** Single-user local CLI, flat-file persistence, CSV export.
- **Out of Scope:** GUI, web/REST API, multi-user concurrency, database server.
- **Known Limitations:** `strtok()`-based `.dat` parsing breaks on commas in passenger names; `scanf()` input validation is incomplete (see [IMPLEMENTATION_PLAN.txt](IMPLEMENTATION_PLAN.txt)).

## 7. Cross-References

- [README.md](README.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [TASK.md](TASK.md)
- [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md)
