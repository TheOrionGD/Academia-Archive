# System Architecture — Cableronx

> **Notice:** This architecture document describes **only the Cableronx web showcase**—a static client-side React application for a **patent-applied** product. It does not represent a backend server, database, or embedded hardware architecture.

---

## 1. Architecture Overview

Cableronx is a **static Single-Page Application (SPA)** built with React 19 and Vite 8. All rendering, navigation, and animations occur in the browser. External communication is limited to:
1. Embedding a demo video from Google Drive (`DemoSection.jsx`).
2. Submitting contact form payloads to Web3Forms (`ContactSection.jsx`).

---

## 2. System Diagram

```mermaid
flowchart TD
    User["Visitor Browser"] --> Index["index.html"]
    Index --> Main["src/main.jsx"]
    Main --> App["src/App.jsx"]
    App --> BG["CyberGridBackground"]
    App --> Sections["10 Showcase Sections (Hero -> CTA)"]
    App --> Footer["Footer"]
    Sections -->|iframe| GDrive["Google Drive Video Preview"]
    Sections -->|POST JSON| Web3Forms["Web3Forms API"]
```

---

## 3. Module Responsibilities

| Module | Responsibility |
|---|---|
| `src/main.jsx` | Mounts `App` into `#root` |
| `src/App.jsx` | Composes `CyberGridBackground`, `<main>` sections, and `Footer` |
| `src/components/HeroSection.jsx` | Scroll-aware `Navbar`, hero headline, LED indicators, 3D device visual |
| `src/components/DemoSection.jsx` | Google Drive video embed and 3-step workflow cards |
| `src/components/SpecsSection.jsx` | Hardware concept specifications (`Snap-Core V2`) and pulse visual |
| `src/components/ContactSection.jsx` | Controlled contact form, Web3Forms `fetch`, and direct contact links |

---

## 4. Known Architectural Limitations

- No backend server, REST/GraphQL API, or database.
- No authentication or session management.
- Pre-order/Early Access buttons are static UI elements.

---

## 5. Related Documentation

- [README.md](README.md)
- [TECH_STACK.md](TECH_STACK.md)
- [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)
