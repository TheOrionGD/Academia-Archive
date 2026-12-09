# UI/UX Design Documentation — Cableronx

> **Notice:** This document describes the UI/UX design of the **Cableronx** product showcase web application—a showcase for a **patent-applied** product, not an established commercial product or full software suite.

---

## 1. Design Philosophy and Principles

- **Dark Cyber-Grid Aesthetic:** High-contrast dark theme with an animated `CyberGridBackground` (`src/components/CyberGridBackground.jsx`).
- **Glassmorphism:** Translucent `.glass-card` containers with subtle borders and glow accents.
- **Hardware-Inspired Indicators:** Multi-LED status dots (green for Charged, cyan for Monitoring, orange for Alert) in `HeroSection.jsx`.

---

## 2. Colour Palette and Typography

### Colour Palette
- **Meta Theme Color:** Olive Green (`#556B2F`) configured in `index.html` (`theme-color` and `msapplication-TileColor`).
- **Documentation & Accent Palette:** Silver (`#C0C0C0`) and Gold (`#C9A227` / `#D4AF77`) accents.
- **LED Status Colors:** Green, Cyan, and Orange indicators.

### Typography
Custom font files stored in `public/fonts/`:
- `papyrus.ttf`
- `VeniteAdoremus-rgRBA.ttf`
- `VeniteAdoremusStraight-Yzo6v.ttf`

---

## 3. Layout System and Navigation

- **Single-Page Vertical Flow:** `src/App.jsx` renders `CyberGridBackground`, `<main>` (10 sequential sections), and `Footer`.
- **Sticky Navigation:** `Navbar` in `HeroSection.jsx` transitions to `.scrolled` when `window.scrollY > 30`, providing anchor links (`#problem`, `#solution`, `#features`, `#trust`, `#pricing`) and a Pre-Order button.

---

## 4. Visual Assets

- **Hero Device Render:** `public/cableronx_hero_device_1778656769196.png`
- **Thermal Heatmap:** `public/phone_overheating_heatmap_1778656797359.png`
- **Favicon:** `public/favicon.png`

---

## 5. Responsive Behaviour and Known Limitations

- Responsive CSS grids and flexboxes adapt across desktop and mobile screens.
- **Known UI/UX Limitations:** Pre-Order and Early Access buttons in `HeroSection.jsx` and `CTASection.jsx` are visual CTAs without an attached checkout modal or backend route.

---

## 6. Related Documentation

- [README.md](README.md)
- [PRD.md](PRD.md)
- [USER_FLOW.md](USER_FLOW.md)
