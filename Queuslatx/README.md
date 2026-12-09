<table align="center" width="100%">
  <tr>
    <td align="center" style="border: 2px solid #C9A227; padding: 28px; background-color: #414A4C;">
      <h1 align="center"><strong>Queuslatx</strong></h1>
      <p align="center">
        <em>A lightweight C-based command-line seat booking and priority waiting list management system.</em>
      </p>
    </td>
  </tr>
</table>

---

<p align="center">
  <em>No banner image asset is currently present in the repository; see Visual Showcase below for CLI output previews.</em>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-C9A227?style=flat-square" alt="License: MIT" /></a>
  <img src="https://img.shields.io/badge/Status-Active%20Prototype-C0C0C0?style=flat-square" alt="Status: Active Prototype" />
  <img src="https://img.shields.io/badge/Built%20With-C%20(GCC%20%2F%20Make)-D4AF77?style=flat-square" alt="Built With: C (GCC / Make)" />
</p>

<p align="center">
  <strong>Linked-list seat management, VIP-prioritized waiting lists, flat-file persistence, and CSV reporting in pure C.</strong>
</p>

---

## 1. Project Title and Tagline

### Queuslatx

Queuslatx is a terminal-based seat booking and waiting list management system written in C. It models seats using a singly linked list (`SeatList`) and pending booking requests using a priority-aware linked-list queue (`BookingQueue`), allowing operators to book seats, manage VIP and standard waitlists, dynamically add or remove seats, search passenger records, persist state to `.dat` files, and export reports to CSV.

**Tagline:** Lightweight C-based seat reservation and VIP-prioritized waiting list management from the command line.

| Project information | Details |
|---|---|
| Project name | Queuslatx |
| Project category | Command-Line Application (CLI) |
| Primary domain | Seat Reservation & Waiting List Management |
| Development status | Active Prototype (core CLI implemented; hardening planned in `IMPLEMENTATION_PLAN.txt`) |
| Primary language | C |
| Main framework | Standard C Library (`stdio.h`, `stdlib.h`, `string.h`, `stdbool.h`) |
| Repository | https://github.com/TheOrionGD/Queuslatx.git |
| License | MIT License |

### Project identity

Queuslatx is a standalone, zero-external-dependency C console application designed around explicit pointer-based data structures (`SeatNode` and `QueueNode`) rather than an external database engine. It targets local terminal environments where a lightweight, compiled binary (`waiting_list`) can manage seat allocations and automatic waitlist promotion.

### Project objectives

1. Manage dynamic seat inventories using a singly linked list with sequential seat numbering.
2. Process booking requests with automatic fallback to a VIP-prioritized FIFO waiting list when a requested seat is occupied.
3. Persist seat and waitlist state across sessions using local `.dat` files (`bookings.dat` and `waitlist.dat`).
4. Provide operational reporting, passenger search, and CSV export capabilities through an interactive CLI menu.

---

## 2. Visual Showcase

### Primary application preview

No screenshot image files exist in the repository (`assets/documentation/screenshots/` is not present). Below is the verified interactive CLI menu output produced by `src/main.c`:

```text
Loading previous data...
No existing seat data found. Starting fresh.

--- Initial Setup ---
Enter total number of seats for this system: 10

----- WAITING LIST MANAGEMENT SYSTEM -----
1. Check seat availability
2. Book a seat
3. Cancel booking
4. Edit booking
5. Display seating chart
6. Save & Exit
7. Manage Seats
8. Search & Reporting
9. View Waitlist
10. Auto-assign next available seat
11. Export to CSV
Enter your choice:
```

*Figure 1: Verified initial setup and main menu output from `src/main.c`.*

### Architecture preview

```mermaid
flowchart TD
    A["CLI Entry (src/main.c)"] --> B["Seat Management (src/seat.c / seat.h)"]
    A --> C["Waitlist Queue (src/queue.c / queue.h)"]
    A --> D["Persistence & CSV Export (src/file_io.c / file_io.h)"]
    B -->|"SeatList (Linked List)"| D
    C -->|"BookingQueue (VIP + FIFO)"| D
    D -->|"bookings.dat & waitlist.dat"| E["Local Flat-File Storage"]
    D -->|"exportToCSV()"| F["CSV Report File"]

    style A fill:#414A4C,stroke:#C9A227,color:#FFFFFF
    style B fill:#414A4C,stroke:#C0C0C0,color:#FFFFFF
    style C fill:#414A4C,stroke:#C0C0C0,color:#FFFFFF
    style D fill:#414A4C,stroke:#D4AF77,color:#FFFFFF
    style E fill:#2C3537,stroke:#C0C0C0,color:#FFFFFF
    style F fill:#2C3537,stroke:#C0C0C0,color:#FFFFFF
```

*Figure 2: Verified module architecture of Queuslatx across `src/main.c`, `src/seat.c`, `src/queue.c`, and `src/file_io.c`.*

### Visual asset information

- Main interface: Interactive text-based console menu (`1`â€“`11`) in `src/main.c`.
- Navigation: Numeric menu selection with sub-menus for Seat Management (`7`) and Search & Reporting (`8`).
- Primary workflow: Load `.dat` files -> initialize seats if none exist -> loop over menu actions -> Save & Exit (`6`).
- Responsive behavior: Standard terminal/console I/O; no graphical or web UI.
- Design characteristics: Modular C source/header separation (`seat`, `queue`, `file_io`, `main`).

---

## 3. About the Project

### Project overview

Queuslatx provides a self-contained seat booking and waiting list manager implemented in C. On startup, it attempts to load existing seat and waitlist records from `bookings.dat` and `waitlist.dat`. If no seat data is found, it prompts the operator for an initial seat count (defaulting to `10` on invalid input) and constructs a linked list of seats.

### Problem statement

Managing seat reservations when demand exceeds capacity requires both tracking current seat occupancy and maintaining a fair, priority-aware queue for waitlisted passengers. Simple array-based trackers lack dynamic seat resizing and automatic waitlist promotion upon cancellation.

### Proposed solution

Queuslatx combines:
- A singly linked list (`SeatList`) for dynamic seat addition/removal, booking, cancellation, editing, and occupancy reporting.
- A priority-aware linked-list queue (`BookingQueue`) that places VIP requests ahead of standard requests while preserving insertion order within each tier.
- Flat-file persistence (`saveData` / `loadData`) and CSV export (`exportToCSV`) for portability.

### Target audience

| Audience | Requirement | Relevant functionality |
|---|---|---|
| Event / Venue Operators | Track seat occupancy and manage cancellations | Booking, cancellation, seating chart, stats |
| VIP / Priority Coordinators | Prioritize VIP passengers on waitlists | VIP flag in `enqueueBooking()` and `processBookingQueue()` |
| C / Systems Learners | Study linked lists, queues, and file I/O in C | Modular `seat.c`, `queue.c`, `file_io.c` |

### Project scope

**Included in the current implementation**

- Interactive CLI menu with 11 operations (`src/main.c`).
- Linked-list seat management: initialize, check availability, book, cancel, edit, display, add/remove seats, search, and statistics (`src/seat.c`).
- VIP-prioritized waitlist queue with automatic processing on booking/cancellation (`src/queue.c`).
- Flat-file save/load (`bookings.dat`, `waitlist.dat`) and CSV export (`src/file_io.c`).

**Partially implemented**

- Input validation: basic checks exist in `src/main.c`, while full centralized input helpers (`readInt`, `readLine`, `readChoice`) are planned in `IMPLEMENTATION_PLAN.txt`.

**Outside the current implementation**

- Graphical user interface (GUI) or web API.
- Multi-user concurrency or network/database server support.
- Automated test suite (planned in `IMPLEMENTATION_PLAN.txt`).

### Current implementation status

The core CLI application compiles and implements all 11 menu options. Hardening tasksâ€”including centralized input validation, comma-safe `.dat` persistence, RFC-style CSV escaping, strict C11 compiler flags, and automated testsâ€”are documented in [IMPLEMENTATION_PLAN.txt](IMPLEMENTATION_PLAN.txt) and [TASK.md](TASK.md).

---

## 4. Why This Project Matters

### Practical problem

Without automated waitlist processing, cancellations leave seats idle or require manual tracking of who requested a seat first and whether they hold VIP status.

### Existing challenges

1. **Manual Waitlist Tracking:** Tracking VIP vs. standard priority manually is error-prone.
2. **Static Capacity:** Fixed-size arrays cannot easily grow or shrink seat counts at runtime.
3. **Session Continuity:** In-memory-only programs lose all bookings when closed.

### Project approach

Queuslatx uses dynamic memory allocation (`malloc`/`free`) for both seats and queue nodes, automatically triggers `processBookingQueue()` after bookings and cancellations, and serializes state to `bookings.dat` and `waitlist.dat` on exit.

### Expected benefits

| Area | Expected benefit | Implementation evidence |
|---|---|---|
| Priority Handling | VIP passengers are promoted ahead of standard passengers | `enqueueBooking()` in [src/queue.c](src/queue.c) |
| Dynamic Capacity | Seats can be added or removed at runtime | `addSeats()` and `removeSeats()` in [src/seat.c](src/seat.c) |
| Data Portability | Bookings and waitlist can be exported to CSV | `exportToCSV()` in [src/file_io.c](src/file_io.c) |

### Limitations and practical considerations

- `bookings.dat` and `waitlist.dat` use comma-delimited `strtok()` parsing, so passenger names containing commas are not safely parsed.
- Memory allocation failures call `exit(1)` directly.
- No automated test suite is currently included in the repository.

---

## 5. Key Features

### Feature 01 â€” Seat Booking & Management

**Purpose:** Manage seat inventory, availability, bookings, edits, and cancellations.

**Description:** Maintains a singly linked list of `SeatNode` structs (`seatNumber`, `isBooked`, `passengerName[50]`).

**How it works:**

1. `initializeSeatList()` creates `totalSeats` nodes numbered `1` to `totalSeats`.
2. `bookSeat()` marks an available seat as booked and copies the passenger name (up to 49 chars).
3. `cancelBooking()` clears the booking and triggers waitlist processing.

**Technical implementation:** `src/seat.c`, `src/seat.h`.

**User benefit:** Supports full seat lifecycle management including dynamic `addSeats()` and `removeSeats()`.

**Implementation status:** IMPLEMENTED_AND_VERIFIED (via code inspection)

### Feature 02 â€” VIP-Prioritized Waiting List

**Purpose:** Queue booking requests for occupied seats and promote them automatically when seats open.

**Description:** `BookingQueue` maintains `front` and `rear` pointers over `QueueNode` structs (`seatNumber`, `isVIP`, `passengerName[50]`).

**How it works:**

1. When `bookSeat()` returns `false`, `enqueueBooking()` inserts VIP requests after existing VIPs (before standard requests) and standard requests at the rear.
2. `processBookingQueue()` attempts to book each queued request and re-queues any that remain occupied.
3. `displayWaitlist()` prints the ordered waitlist.

**Technical implementation:** `src/queue.c`, `src/queue.h`.

**User benefit:** Ensures VIPs are prioritized while preserving FIFO order within each tier.

**Implementation status:** IMPLEMENTED_AND_VERIFIED (via code inspection)

### Feature 03 â€” Persistence & CSV Export

**Purpose:** Save/restore application state across runs and export reports.

**Description:** Reads and writes `bookings.dat` and `waitlist.dat`, and exports combined data to a user-specified `.csv` file.

**How it works:**

1. On startup, `loadData()` reads `bookings.dat` and `waitlist.dat` if present.
2. On menu option `6` (Save & Exit), `saveData()` writes current seats and waitlist to disk.
3. On menu option `11`, `exportToCSV()` writes `Type,SeatNumber,PassengerName,Status/VIP` rows.

**Technical implementation:** `src/file_io.c`, `src/file_io.h`.

**User benefit:** Preserves state between sessions and enables spreadsheet analysis.

**Implementation status:** IMPLEMENTED_AND_VERIFIED (with known comma-parsing limitation)

### Feature inventory

| Feature | Module | Status | Verification evidence |
|---|---|---|---|
| Seat Booking & Management | `src/seat.c` | Implemented | Verified in `src/seat.c` & `src/main.c` |
| VIP-Prioritized Waitlist | `src/queue.c` | Implemented | Verified in `src/queue.c` & `src/main.c` |
| Flat-File Persistence | `src/file_io.c` | Implemented | `saveData()` / `loadData()` in `src/file_io.c` |
| CSV Export | `src/file_io.c` | Implemented | `exportToCSV()` in `src/file_io.c` |
| Search & Reporting | `src/seat.c` | Implemented | `searchPassenger()` / `reportBookingStats()` |
| Auto-Assign Next Seat | `src/seat.c` | Implemented | `getNextAvailableSeat()` in `src/main.c` |

### Supporting capabilities

- Case-insensitive/substring passenger search (`searchPassenger()`).
- Occupancy statistics (`reportBookingStats()`).
- Dynamic seat addition and removal (`addSeats()`, `removeSeats()`).

---

## 6. How It Works

### System execution overview

The application starts in `main()` (`src/main.c`), initializes `SeatList` and `BookingQueue`, and calls `loadData()`. If `seatList.head == NULL`, it prompts for the initial seat count. It then enters an infinite `while (1)` loop displaying the 11-option menu until option `6` (Save & Exit) is selected.

### Primary execution lifecycle

```mermaid
flowchart TD
    A["Start main()"] --> B["initQueue() & loadData()"]
    B --> C{"seatList.head == NULL?"}
    C -->|"Yes"| D["Prompt totalSeats & initializeSeatList()"]
    C -->|"No"| E["Display Main Menu (1-11)"]
    D --> E
    E --> F["Read User Choice"]
    F -->|"1-5, 7-11"| G["Execute Seat / Queue / File Operation"]
    G --> E
    F -->|"6: Save & Exit"| H["saveData() -> freeSeatList() -> freeQueue() -> exit(0)"]

    style A fill:#414A4C,stroke:#C9A227,color:#FFFFFF
    style E fill:#414A4C,stroke:#D4AF77,color:#FFFFFF
    style H fill:#414A4C,stroke:#C0C0C0,color:#FFFFFF
```

### Request processing

1. **Input:** Standard input (`stdin`) via `scanf()` and `fgets()`.
2. **Validation:** Range checks on `seatNumber` (`1..totalSeats`) and `scanf()` return checks on menu choices.
3. **Processing:** Calls functions in `seat.c`, `queue.c`, or `file_io.c`.
4. **Persistence:** In-memory linked lists until `saveData()` writes `bookings.dat` and `waitlist.dat`.
5. **Response:** Formatted `printf()` output to `stdout`.
6. **Error handling:** Prints error messages to `stdout`/`stderr`; `malloc()` failures call `exit(1)`.

### Component interaction

`src/main.c` orchestrates `SeatList` (`src/seat.c`), `BookingQueue` (`src/queue.c`), and `file_io` (`src/file_io.c`). `queue.c` includes `seat.h` so `processBookingQueue()` can call `bookSeat()` directly.

### Data lifecycle

Data enters via `loadData()` or user input, resides in heap-allocated `SeatNode` and `QueueNode` structs, is serialized to `.dat` files on `Save & Exit`, and is freed via `freeSeatList()` and `freeQueue()`.

### Failure handling

Invalid menu choices clear the input buffer and re-prompt. Missing `.dat` files on startup print `"No existing seat data found. Starting fresh."` and proceed to initial setup.

---

## 7. Technology Stack

### Technology overview

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Language | C | GCC default | Core application logic |
| Build Tool | GNU Make | Standard | Compilation and linking |
| Compiler | GCC | Standard | Compiles `src/*.c` to `waiting_list` |
| Standard Library | C Standard Library | System | I/O, memory allocation, string handling |
| Storage | Flat `.dat` & `.csv` files | N/A | Local persistence and reporting |

### Programming languages

- **C:** Used for all source and header files (`src/main.c`, `src/seat.c`, `src/queue.c`, `src/file_io.c`).

### Frontend technologies

- Terminal/Console CLI (`printf`, `scanf`, `fgets`).

### Backend technologies

- Compiled native C binary (`waiting_list`).

### Database and storage

- Local flat files: `bookings.dat` (seats) and `waitlist.dat` (queue), plus user-named `.csv` exports.

### External integrations

| Integration | Purpose | Connection method | Status |
|---|---|---|---|
| None | Zero external APIs or services | N/A | Verified in codebase |

### Development and build tools

- `Makefile` using `gcc` with `-Wall -Wextra -g`.

---

## 8. Application Preview

### Interface overview

All interactions occur in a terminal window via numbered menus.

### Main Menu

**Purpose:** Central dispatch for all 11 operations.

**Main elements:**
- Seat availability check (`1`), booking (`2`), cancellation (`3`), editing (`4`), seating chart (`5`).
- Save & Exit (`6`), Manage Seats (`7`), Search & Reporting (`8`), View Waitlist (`9`), Auto-assign (`10`), Export to CSV (`11`).

**User interaction:** Enter an integer `1`â€“`11` and follow the subsequent prompts.

### Non-visual project preview

Sample CSV export output generated by `exportToCSV()`:

```csv
Type,SeatNumber,PassengerName,Status/VIP
Booking,1,Alice Smith,N/A
Waitlist,1,Bob Jones,VIP
```

---

## 9. Getting Started

### Prerequisites

| Requirement | Minimum version | Purpose |
|---|---|---|
| GCC | Any modern C compiler | Compile C source files |
| Make | GNU Make | Run `Makefile` build targets |

### Clone the repository

```bash
git clone https://github.com/TheOrionGD/Queuslatx.git
cd Queuslatx
```

### Install dependencies

No external libraries or package managers are required.

### Environment configuration

No environment variables are used by the application (see [.env.example](.env.example)).

### Build the application

```bash
make
```

### Start the development environment

Run the compiled binary:

```bash
./waiting_list
```

*(On Windows with MinGW/GCC, run `waiting_list.exe`.)*

### Run tests

No automated test suite is currently present in the repository.

### Clean build artifacts

```bash
make clean
```

---

## 10. How to Use

### Initial access

Run `./waiting_list`. If `bookings.dat` does not exist, enter the total number of seats when prompted.

### Main application workflow

1. Select `2` to book a seat (enter seat number, passenger name, and VIP status `1`/`0`).
2. If the seat is occupied, the passenger is automatically added to the waitlist.
3. Select `3` to cancel a booking; the waitlist is automatically processed to fill the freed seat.
4. Select `5` to view the seating chart or `9` to view the waitlist.
5. Select `6` to save data to `bookings.dat` and `waitlist.dat` and exit cleanly.

### Ending a session

Always exit via option `6` (Save & Exit) to ensure in-memory changes are written to disk and heap memory is freed.

---

## 11. Project Highlights

### Engineering highlights

- **Zero-Dependency C Implementation:** Uses only standard C headers (`stdio.h`, `stdlib.h`, `string.h`, `stdbool.h`).
- **Priority-Aware Queue:** `enqueueBooking()` inserts VIPs ahead of standard entries while preserving FIFO order within each group.
- **Modular Structure:** Cleanly separates seat logic, queue logic, file I/O, and CLI dispatch.

### Implementation status summary

| Area | Status | Notes |
|---|---|---|
| Core CLI & Data Structures | Implemented | All 11 menu options present |
| Hardening & Automated Tests | Planned | Documented in `IMPLEMENTATION_PLAN.txt` |

---

## 12. Technical Overview

### Project structure

```text
Queuslatx/
â”‚
â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ main.c
â”‚   â”œâ”€â”€ seat.c
â”‚   â”œâ”€â”€ seat.h
â”‚   â”œâ”€â”€ queue.c
â”‚   â”œâ”€â”€ queue.h
â”‚   â”œâ”€â”€ file_io.c
â”‚   â””â”€â”€ file_io.h
â”‚
â”œâ”€â”€ .env.example
â”œâ”€â”€ IMPLEMENTATION_PLAN.txt
â”œâ”€â”€ LICENSE
â”œâ”€â”€ Makefile
â””â”€â”€ README.md
```

### Module responsibilities

| Module | Responsibility | Main implementation |
|---|---|---|
| CLI & Entry | Menu loop, user prompts, orchestration | [src/main.c](src/main.c) |
| Seat Management | Linked list CRUD, search, stats | [src/seat.c](src/seat.c) |
| Waitlist Queue | VIP-prioritized queue & processing | [src/queue.c](src/queue.c) |
| File I/O | `.dat` persistence & CSV export | [src/file_io.c](src/file_io.c) |

---

## 13. Security and Reliability

### Authentication & Authorization

Not applicable; Queuslatx is a single-user local CLI application with no authentication or role system.

### Known limitations

- `strtok()`-based `.dat` parsing breaks if passenger names contain commas.
- `scanf()` calls in several menu paths do not validate all edge cases.
- `malloc()` failures terminate the process via `exit(1)`.

---

## 14. Testing and Deployment

### Testing strategy

Manual CLI testing. Automated unit tests and sanitizer builds (`AddressSanitizer`, `UndefinedBehaviorSanitizer`) are planned in [IMPLEMENTATION_PLAN.txt](IMPLEMENTATION_PLAN.txt).

### Build verification

```bash
make
```

---

## 15. Future Improvements

### Planned technical improvements

1. **Centralized Input Helpers:** Add `readInt()`, `readLine()`, and `readChoice()` in `src/main.c`.
2. **Safe Persistence & CSV Escaping:** Replace comma-delimited `strtok()` parsing with a versioned format and RFC-style CSV escaping.
3. **Automated Tests & Sanitizers:** Add a test target and sanitizer builds in `Makefile`.

---

## 16. Skills Demonstrated

### Technical skills

| Skill | Application in this project | Evidence |
|---|---|---|
| C Programming | Pointers, structs, dynamic memory | `src/*.c`, `src/*.h` |
| Data Structures | Singly linked list & priority queue | `SeatList`, `BookingQueue` |
| File I/O | Flat-file serialization & CSV export | `src/file_io.c` |
| Build Automation | `Makefile` compilation rules | `Makefile` |

---

## 17. Author Profile

### Project author

**TheOrionGD**

Creator and maintainer of Queuslatx.

### Profiles

- GitHub: [https://github.com/TheOrionGD](https://github.com/TheOrionGD)
- LinkedIn: [https://www.linkedin.com/in/theoriongd/](https://www.linkedin.com/in/theoriongd/)

---

## 18. License and Acknowledgements

### License

This project is distributed under the **MIT License**.

See the [LICENSE](LICENSE) file for complete licensing terms.

### Final note

Queuslatx is an active C CLI prototype with core booking, waitlist, and persistence features implemented, and a documented hardening roadmap in [IMPLEMENTATION_PLAN.txt](IMPLEMENTATION_PLAN.txt).

---

<p align="center">
  <sub>Powered by C, GCC, and GNU Make Â· Developed and maintained by <a href="https://github.com/TheOrionGD">TheOrionGD</a></sub>
</p>

<p align="center">
  <sub>Part of TheOrionGD Product Line Â· Queuslatx</sub>
</p>

---

## Academic Course Context

This project was built for the following academic course/milestone:

| Field | Details |
|---|---|
| **Semester** | SEM-2 |
| **Course Code** | `CGB1122` |
| **Course Name** | Data Structures |
| **Credits** | 4 |
| **Result / Status** | B (Pass) |

---

## 19. Academic Course Mapping

This project was developed as part of the academic coursework undertaken during the Bachelor of Engineering in Computer Science and Engineering.

| Academic Detail | Information |
|---|---|
| Semester | SEM-2 |
| Course Code | CGB1122 |
| Course Name | Data Structures |
| Project Directory | Queuslatx |

### Academic Context

Queuslatx directly implements foundational **Data Structures (`CGB1122`)** in pure C, modeling dynamic seat inventories with a singly linked list (`SeatList` / `SeatNode`) and pending reservations with a VIP-prioritized FIFO linked-list queue (`BookingQueue` / `QueueNode`).

### Concepts Applied

- Singly Linked Lists (`SeatList` for dynamic seat addition, removal, booking, and cancellation)
- Priority-Aware FIFO Queues (`BookingQueue` placing VIP requests ahead of standard requests)
- Flat-File Persistence in C (`bookings.dat` and `waitlist.dat` binary/structured I/O and CSV export)
