# Feature Acceptance Criteria — Cableronx

> **Notice:** Acceptance criteria for the **Cableronx** patent-applied product showcase web application.

---

## 1. Showcase Navigation & Rendering (`HeroSection.jsx`, `App.jsx`)
- **Precondition:** Application built/served via Vite (`npm run dev` or `npm run preview`).
- **Expected Behaviour:** All 10 `<main>` sections, `CyberGridBackground`, and `Footer` render without runtime errors; `Navbar` adds `.scrolled` class when `window.scrollY > 30`.
- **Verification Status:** Verified by code inspection; runtime build requires `npm install` first.

## 2. Live Demo Video Embed (`DemoSection.jsx`)
- **Expected Behaviour:** Renders the Google Drive `<iframe>` preview and 3 numbered workflow cards (*Set Cutoff*, *Plug In*, *Sleep Easy*).
- **Verification Status:** Verified by code inspection.

## 3. Contact Form Submission (`ContactSection.jsx`)
- **Positive Scenario:** Non-empty `name`, `email`, and `message` with a valid Web3Forms `access_key` returns `result.success === true`, sets `submitted = true`, and clears the form.
- **Negative Scenario:** Empty fields are ignored (`if (!form.name || !form.email || !form.message) return;`); network errors display `'Failed to connect. Please check your internet.'`.
- **Verification Status:** Partially verified (placeholder `YOUR_ACCESS_KEY_HERE` must be replaced for live submission).

---

## 4. Related Documentation
- [README.md](README.md)
- [PRD.md](PRD.md)
- [TASK.md](TASK.md)
