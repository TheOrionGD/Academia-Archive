# UI/UX Design Documentation

## 1. Design philosophy

The interface uses a dark charcoal dashboard with silver text and borders and gold highlights. It prioritizes direct status controls, compact counters, and readable feedback.

Source: [README](README.md), [User flows](USER_FLOW.md), [styles.css](src/main/webapp/css/styles.css), [index.html](src/main/webapp/index.html).

## 2. Silver and gold palette

| Role | CSS variable | Value |
|---|---|---|
| Primary background | `--bg-main` | `#0E0E10` |
| Secondary background | `--bg-secondary` | `#1A1A1D` |
| Elevated surface | `--bg-elevated` | `#222326` |
| Silver | `--silver-main` | `#C0C0C0` |
| Soft silver | `--silver-soft` | `#D9D9D9` |
| Gold | `--gold-main` | `#D4AF37` |
| Gold hover | `--gold-hover` | `#C9A227` |

## 3. Typography

The page uses the system font stack: Inter when available, then system UI, Segoe UI, and sans-serif fallbacks. No custom font file or typography framework is included.

## 4. Layout

- Full-height dark body with radial gold tint.
- Flexbox topbar for brand and navigation.
- CSS Grid page shell with 32px padding and 24px gaps.
- 24px rounded cards.
- Student grid: `repeat(auto-fit, minmax(240px, 1fr))`.
- Hero card: desktop two-column grid.
- KPI cards: two-column grid.

## 5. Components

| Component | Behaviour |
|---|---|
| Top navigation | Switches between Mark Attendance and View Records |
| Hero card | Shows heading and two counters |
| KPI card | Displays total or marked student count |
| Student card | Displays ID, name, Present and Absent controls |
| Present card | Applies a green-tinted present state |
| Date input | Uses native browser date selection |
| Alert bar | Displays temporary success or error feedback |
| Records table | Displays date, student name, and status |
| Empty state | Displays text when no records exist |

## 6. Navigation

The interface is one page with two AngularJS view states:

1. Mark Attendance.
2. View Records.

There are no separate Angular route definitions.

## 7. Responsive behavior

At `max-width: 860px`, the stylesheet changes hero, section head, action, and filter layouts toward a single column. The navigation may wrap. Student cards use `auto-fit`, allowing the number of columns to vary.

No browser automation or viewport verification is included.

## 8. Interactions

- Navigation updates `main.view`.
- Status buttons update in-memory student status.
- Mark All Present updates every student.
- Submit disables the submit control while loading.
- Alerts clear after five seconds.
- Switching to View Records loads attendance.
- Filter and Clear reload attendance records.

## 9. Animations

The stylesheet uses transitions for navigation, card movement, input focus, and component borders. No reduced-motion media query or animation library is implemented.

## 10. Accessibility

- The document declares English and a viewport.
- Date inputs have labels in the marking section.
- Table headings identify record columns.
- No accessibility audit, keyboard test, contrast test, skip navigation, or complete ARIA strategy is present.

## 11. Existing visual assets

- [Application favicon](src/main/webapp/favicon.png) is the only verified image asset.
- No application screenshots or project banner are stored.
- [landing.html](src/main/webapp/landing.html) is a static page but is not linked by `index.html` or the servlet mappings.

## 12. Known limitations

- No loading skeleton.
- Generic error messages in several catches.
- No student creation form.
- No authentication UI.
- No automated visual tests.
- No explicit reduced-motion support.
