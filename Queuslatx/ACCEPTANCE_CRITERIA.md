# Acceptance Criteria — Queuslatx

## 1. Seat Management (`src/seat.c`)

- **AC-01 (Initialization):** Given no `bookings.dat`, entering `N > 0` creates `N` unbooked seats numbered `1..N`; invalid input defaults to `10`.
  - *Status:* Implemented (`src/main.c`, `src/seat.c`).
- **AC-02 (Booking):** Booking an available seat `1..totalSeats` sets `isBooked = true` and stores `passengerName` (up to 49 chars).
  - *Status:* Implemented.
- **AC-03 (Cancellation):** Cancelling a booked seat sets `isBooked = false`, clears `passengerName`, and triggers `processBookingQueue()`.
  - *Status:* Implemented.

## 2. Waitlist Priority (`src/queue.c`)

- **AC-04 (VIP Priority):** A VIP (`isVIP == true`) enqueued after Standard entries is placed ahead of all Standard entries and after existing VIP entries.
  - *Status:* Implemented.
- **AC-05 (FIFO within Tier):** Standard entries remain in insertion order; VIP entries remain in insertion order among VIPs.
  - *Status:* Implemented.

## 3. Persistence & Export (`src/file_io.c`)

- **AC-06 (Save & Load):** Exiting via option `6` writes `bookings.dat` and `waitlist.dat`; relaunching restores the exact seat and waitlist state (assuming no commas in passenger names).
  - *Status:* Implemented (comma limitation tracked in [IMPLEMENTATION_PLAN.txt](IMPLEMENTATION_PLAN.txt)).
- **AC-07 (CSV Export):** Option `11` writes a CSV file with header `Type,SeatNumber,PassengerName,Status/VIP`.
  - *Status:* Implemented.
