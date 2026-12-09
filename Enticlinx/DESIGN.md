# UI/UX Design Documentation — Enticlinx

> **Related Documentation:** [README](Readme.md) · [PRD](PRD.md) · [User Flow](USER_FLOW.md) · [Tech Stack](TECH_STACK.md)

## 1. Design Philosophy and Principles

Enticlinx is designed as a **data-dense, role-aware clinical workspace** that prioritizes clarity, fast scanning of structured medical entities, and clear visual hierarchy for clinical review and ICD-11 coding.

## 2. Colour Palette and Typography

### Brand & Diagram Identity (Silver & Gold)
- **Primary Gold:** `#C9A227` / `#D4AF77` (accents, active borders, badges)
- **Charcoal Slate:** `#414A4C` (headers, primary dark surfaces)
- **Silver / Platinum:** `#C0C0C0` / `#E5E4E2` (secondary surfaces, borders, neutral badges)
- **Light Surface:** `#F8F6F0` (clean reading surfaces)

### Typography & Styling
- Implemented via **Tailwind CSS 4** (`@tailwindcss/vite` `4.1.14` in `frontend/package.json`) and `frontend/src/index.css`.

## 3. Component Design and Reusable Patterns

- **Data Tables:** Powered by `@tanstack/react-table` (`8.21.3`) for sorting, filtering, and structured clinical entity/audit views.
- **Charts & Analytics:** Powered by `recharts` (`3.8.0`) for clinical and administrative dashboards.
- **Icons & Motion:** `lucide-react` (`0.546.0`) for consistent clinical/UI iconography and `motion` (`12.23.24`) for smooth transitions.
- **State Management:** `zustand` (`5.0.11`) in `frontend/src/store/` and React contexts in `frontend/src/contexts/`.

## 4. Navigation and Page Layouts

- Client-side routing is managed by `react-router-dom` (`7.13.1`) in `frontend/src/router/`.
- Views and pages are organized under `frontend/src/pages/` and `frontend/src/views/`, with shared UI primitives in `frontend/src/components/`.

## 5. Responsive Design & Accessibility

- Tailwind CSS 4 utility classes provide responsive breakpoints for desktop and tablet/mobile viewports.
- **Known UI/UX Limitations:** No dedicated `assets/documentation/screenshots/` files are currently committed in the repository; only the brand logo (`logo.png`, `frontend/public/logo.png`, `backend/static/logo_source.png`) is present.
