# API Documentation — Queuslatx

> **Note:** Queuslatx is a standalone C CLI application with **no HTTP/REST/GraphQL API**. This document records the internal C module interfaces (`seat.h`, `queue.h`, `file_io.h`).

## 1. Seat Module (`src/seat.h`)

| Function | Signature | Description |
|---|---|---|
| `createSeatNode` | `SeatNode* createSeatNode(int seatNumber)` | Allocates and initializes a `SeatNode` |
| `initializeSeatList` | `void initializeSeatList(SeatList* seatList, int totalSeats)` | Creates `totalSeats` sequential nodes |
| `isSeatAvailable` | `bool isSeatAvailable(SeatList* seatList, int seatNumber)` | Returns `true` if seat exists and is unbooked |
| `bookSeat` | `bool bookSeat(SeatList* seatList, int seatNumber, const char* passengerName)` | Books seat if available; returns `false` otherwise |
| `cancelBooking` | `void cancelBooking(SeatList* seatList, int seatNumber)` | Clears booking for `seatNumber` |
| `editBooking` | `void editBooking(SeatList* seatList, int seatNumber, const char* passengerName)` | Updates `passengerName` on a booked seat |
| `displaySeatingChart` | `void displaySeatingChart(SeatList* seatList)` | Prints all seats and their status |
| `getNextAvailableSeat` | `int getNextAvailableSeat(SeatList* seatList)` | Returns lowest unbooked `seatNumber`, or `-1` |
| `addSeats` | `void addSeats(SeatList* seatList, int numSeats)` | Appends `numSeats` new seats |
| `removeSeats` | `void removeSeats(SeatList* seatList, int numSeats)` | Removes `numSeats` from the end of the list |
| `searchPassenger` | `void searchPassenger(SeatList* seatList, const char* name)` | Searches booked seats by passenger name |
| `reportBookingStats` | `void reportBookingStats(SeatList* seatList)` | Prints total, booked, and available counts |
| `freeSeatList` | `void freeSeatList(SeatList* seatList)` | Frees all `SeatNode`s |

## 2. Queue Module (`src/queue.h`)

| Function | Signature | Description |
|---|---|---|
| `initQueue` | `void initQueue(BookingQueue* queue)` | Initializes `front` and `rear` to `NULL` |
| `enqueueBooking` | `void enqueueBooking(BookingQueue* queue, int seatNumber, const char* passengerName, bool isVIP)` | Inserts VIPs ahead of standard entries (FIFO per tier) |
| `dequeueBooking` | `QueueNode* dequeueBooking(BookingQueue* queue)` | Removes and returns the front `QueueNode` |
| `processBookingQueue` | `void processBookingQueue(SeatList* seatList, BookingQueue* queue)` | Attempts to book queued entries; re-queues remaining |
| `displayWaitlist` | `void displayWaitlist(BookingQueue* queue)` | Prints all waitlisted entries in order |
| `freeQueue` | `void freeQueue(BookingQueue* queue)` | Frees all `QueueNode`s |

## 3. File I/O Module (`src/file_io.h`)

| Function | Signature | Description |
|---|---|---|
| `saveData` | `void saveData(SeatList* seatList, BookingQueue* queue, const char* seatFile, const char* queueFile)` | Saves seats and waitlist to `.dat` files |
| `loadData` | `void loadData(SeatList* seatList, BookingQueue* queue, const char* seatFile, const char* queueFile)` | Loads seats and waitlist from `.dat` files |
| `exportToCSV` | `void exportToCSV(SeatList* seatList, BookingQueue* queue, const char* filename)` | Exports bookings and waitlist to CSV |
