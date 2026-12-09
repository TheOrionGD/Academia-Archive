# User Flow Documentation — Queuslatx

## 1. User Roles

Queuslatx has a single **Operator** role interacting via the terminal CLI. Waitlisted passengers have a `VIP` (`1`) or `Standard` (`0`) priority attribute.

## 2. Main Application Journey

```mermaid
flowchart TD
    Start(["Launch ./waiting_list"]) --> Load["loadData(bookings.dat, waitlist.dat)"]
    Load --> Check{"Existing seats loaded?"}
    Check -->|"No"| Setup["Prompt totalSeats (default 10)"]
    Check -->|"Yes"| Menu["Main Menu (1-11)"]
    Setup --> Menu
    Menu -->|"2: Book"| Book{"Seat available?"}
    Book -->|"Yes"| Booked["Seat Booked"]
    Book -->|"No"| Wait["enqueueBooking() (VIP ahead of Standard)"]
    Booked --> Menu
    Wait --> Menu
    Menu -->|"3: Cancel"| Cancel["cancelBooking() -> processBookingQueue()"]
    Cancel --> Menu
    Menu -->|"6: Save & Exit"| Save["saveData() -> free memory -> exit(0)"]

    style Start fill:#414A4C,stroke:#C9A227,color:#FFFFFF
    style Menu fill:#414A4C,stroke:#D4AF77,color:#FFFFFF
    style Save fill:#414A4C,stroke:#C0C0C0,color:#FFFFFF
```

## 3. Core Workflows

1. **Booking & Waitlist Fallback (Option `2`):** Operator enters seat number, passenger name, and VIP flag (`1`/`0`). If available, the seat is booked immediately; otherwise, the request is added to `BookingQueue`.
2. **Cancellation & Auto-Promotion (Option `3`):** Operator enters seat number. `cancelBooking()` frees the seat, and `processBookingQueue()` immediately checks if any waitlisted passenger can be assigned to it.
3. **Save & Exit (Option `6`):** Persists `bookings.dat` and `waitlist.dat`, frees all heap memory, and exits.
