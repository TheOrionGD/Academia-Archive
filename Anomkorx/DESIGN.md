# UI/UX Design Documentation — Anomkorx

> **Related Documentation:** [README](README.md) · [PRD](PRD.md) · [User Flow](USER_FLOW.md) · [Tech Stack](TECH_STACK.md)

---

## 1. Design Philosophy and Principles

Anomkorx's frontend (`front-end/src/`) is designed as a focused **Security Operations Center (SOC)** interface:
- **Clarity under load:** High-contrast data visualizations (`AnomalyChart.jsx`) and structured tables (`IncidentTable.jsx`) prioritize rapid triage.
- **Real-time responsiveness:** Live WebSocket updates (`useSocket.js`) and React Query caching (`@tanstack/react-query`) keep metrics current without manual refreshes.

---

## 2. Colour Palette and Typography

- **Styling Engine:** Tailwind CSS (`tailwindcss@^3.4.19`) configured in `front-end/tailwind.config.js` and `front-end/src/styles/index.css`.
- **Brand / Diagram Identity:** Silver and Gold accents (`#D4AF77` gold border, `#C9A227` accent, `#C0C0C0` silver lines, `#414A4C` slate surface, `#E5E4E2` platinum text).
- **Iconography:** `lucide-react@^1.7.0`.

---

## 3. Spacing, Sizing, and Layout System

- **Shell Layout:** `front-end/src/components/Layout/Layout.jsx` composes a persistent `Sidebar.jsx` and `Header.jsx` around the active page view.
- **Virtualized Lists:** `react-window@^1.8.11` is included in `package.json` for efficient rendering of large event/alert lists.

---

## 4. Component Design and Reusable Patterns

| Component | Path | Purpose |
|---|---|---|
| `ProtectedRoute` | `front-end/src/components/Auth/ProtectedRoute.jsx` | Guards authenticated routes |
| `AnomalyChart` | `front-end/src/components/Dashboard/AnomalyChart.jsx` | Recharts time-series anomaly visualization |
| `IncidentTable` | `front-end/src/components/Dashboard/IncidentTable.jsx` | Tabular incident display |
| `Badge` & `Card` | `front-end/src/components/UI/Badge.jsx`, `Card.jsx` | Reusable status badges and container cards |

---

## 5. Navigation and Page Layouts

Routing is managed by `react-router-dom@^7.14.0` in `front-end/src/App.jsx`:
- `Login.jsx` & `Register.jsx` — Public authentication views.
- `Dashboard.jsx` — Primary SOC overview.
- `AlertsPage.jsx` — Alert inspection and filtering.
- `IncidentsPage.jsx` — Incident tracking.
- `OtherPages.jsx` — Additional auxiliary views.

---

## 6. Responsive Design Behaviour

Built with Tailwind CSS responsive utility classes to adapt across desktop and tablet SOC viewports.

---

## 7. Interaction Patterns and Animations

- Custom hooks (`useAlerts.js`, `useAnomalies.js`, `useIncidents.js`, `useTimeline.js`, `useTopIPs.js`) encapsulate data fetching and loading states.
- Zustand (`useStore.js`) manages client-side global state.

---

## 8. Accessibility Considerations

- Semantic HTML structure via React components and `lucide-react` icons.
- Full WCAG audit has not been formally conducted.

---

## 9. Existing Screenshots and Design References

- Verified visual assets in the repository: `front-end/src/assets/hero.png`, `front-end/src/assets/favicon.png`, `front-end/public/favicon.svg`, `front-end/public/icons.svg`.
- No pre-captured UI screenshots exist in `assets/documentation/screenshots/`.

---

## 10. Known UI/UX Limitations

- No formal automated UI/E2E browser test suite (e.g., Playwright/Cypress) is currently configured in `front-end/package.json`.
