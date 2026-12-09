# Technology Stack Documentation — Cableronx

> **Notice:** This document lists only the technologies verified in the **Cableronx** showcase repository (`package.json`, `vite.config.js`, `eslint.config.js`, and `src/`). This is a **product showcase** for a **patent-applied** product, not the full hardware or backend software.

---

## 1. Core Stack

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| **Language** | JavaScript (ES Modules / JSX) & CSS | ES2020+ | UI components, state, and styling |
| **Frontend Framework** | React & React DOM | `^19.2.4` | Component-based single-page application |
| **Build Tool** | Vite (`@vitejs/plugin-react`) | `^8.0.1` (`^6.0.1`) | Dev server and production bundling |
| **Animations** | GSAP | `^3.15.0` | UI motion and animations |
| **Icons** | Lucide React | `^1.14.0` | Vector UI icons |
| **Linter** | ESLint | `^9.39.4` | Code quality and React Hooks linting |

---

## 2. Backend, Database, and Authentication

- **Backend:** None. Cableronx is a static client-side application.
- **Database:** None.
- **Authentication:** None.

---

## 3. External APIs and Integrations

| Integration | Purpose | Status |
|---|---|---|
| **Web3Forms** (`https://api.web3forms.com/submit`) | Client-side contact form submission in `src/components/ContactSection.jsx` | Configured with placeholder `YOUR_ACCESS_KEY_HERE` (not operationally verified without a live key) |
| **Google Drive** (`<iframe>` embed) | Demo video playback in `src/components/DemoSection.jsx` | Configured with preview URL |

---

## 4. Related Documentation

- [README.md](README.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
