# UI/UX Design Documentation — Queuslatx

## 1. Design Philosophy and Principles

Queuslatx is a **command-line interface (CLI)** application. Its design prioritizes:
- **Simplicity:** Numbered menu dispatch (`1`–`11`) with clear text prompts.
- **Immediate Feedback:** Every action prints a confirmation or error message to `stdout`.
- **Predictable Navigation:** Sub-menus (`Manage Seats`, `Search & Reporting`) return cleanly to the main loop.

## 2. Colour Palette and Typography

- **Terminal UI:** Uses default host terminal font and foreground/background colors (no ANSI color codes are currently emitted).
- **Documentation & Diagrams:** Follows the project's **Silver and Gold** identity (`#C9A227` Gold, `#D4AF77` Light Gold, `#C0C0C0` Silver, `#414A4C` Slate Charcoal).

## 3. Navigation and Page Layouts

- **Initial Setup:** Displayed only when `bookings.dat` is absent or empty.
- **Main Menu (`1`–`11`):**
  - `1` Check seat availability
  - `2` Book a seat
  - `3` Cancel booking
  - `4` Edit booking
  - `5` Display seating chart
  - `6` Save & Exit
  - `7` Manage Seats (`1. Add Seats`, `2. Remove Seats`)
  - `8` Search & Reporting (`1. Search Passenger`, `2. View Statistics`)
  - `9` View Waitlist
  - `10` Auto-assign next available seat
  - `11` Export to CSV

## 4. Known UI/UX Limitations

- Invalid non-numeric input in some `scanf()` prompts (e.g., seat number or VIP flag) is not uniformly guarded across all branches.
- No pagination for large seating charts or waitlists.
