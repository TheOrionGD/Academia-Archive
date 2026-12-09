# Database & Persistence Schema — Queuslatx

## 1. Storage Overview

Queuslatx does not use a relational or NoSQL database engine. It persists in-memory C data structures to two local comma-delimited flat files:
- `bookings.dat` (seat inventory and bookings)
- `waitlist.dat` (pending waitlist entries)

## 2. In-Memory Data Structures

### `SeatNode` (`src/seat.h`)

| Field | Type | Constraints | Description |
|---|---|---|---|
| `seatNumber` | `int` | `1..totalSeats` | Unique sequential seat identifier |
| `isBooked` | `bool` | `true` / `false` | Occupancy flag |
| `passengerName` | `char[50]` | Max 49 chars + `\0` | Passenger name (empty if available) |
| `next` | `SeatNode*` | Nullable pointer | Next node in `SeatList` |

### `QueueNode` (`src/queue.h`)

| Field | Type | Constraints | Description |
|---|---|---|---|
| `seatNumber` | `int` | Target seat number | Requested seat |
| `isVIP` | `bool` | `true` / `false` | VIP priority flag |
| `passengerName` | `char[50]` | Max 49 chars + `\0` | Waitlisted passenger name |
| `next` | `QueueNode*` | Nullable pointer | Next node in `BookingQueue` |

## 3. Flat-File Formats

### `bookings.dat`

- **Line 1:** `<totalSeats>` (integer)
- **Subsequent lines:** `<seatNumber>,<isBooked (1|0)>,<passengerName>`

Example:
```text
3
1,1,Alice Smith
2,0,
3,1,Bob Jones
```

### `waitlist.dat`

- **Each line:** `<seatNumber>,<isVIP (1|0)>,<passengerName>`

Example:
```text
1,1,Charlie Brown
1,0,Dana White
```

## 4. Data Integrity Considerations

- `loadData()` uses `strtok(line, ",")`, so passenger names containing commas will corrupt parsing (tracked in [IMPLEMENTATION_PLAN.txt](IMPLEMENTATION_PLAN.txt)).
- State is only persisted when exiting via option `6` (`Save & Exit`).
