# Product Requirements Document (PRD) — Cableronx

> **Notice:** This repository is **only a web showcase** for **Cableronx**, a **patent-applied** smart physical charging disconnect system. It is **not** an established commercial product and does **not** contain the embedded hardware firmware, mobile companion app, or backend services.

---

## 1. Product Overview and Vision

**Cableronx** is a patent-applied IoT-enabled smart physical charging disconnect system designed to protect smartphone batteries from overnight overcharging and thermal stress. This repository implements the **public product showcase web application** built with React 19 and Vite 8.

- **Vision:** Communicate the problem of overnight battery degradation and demonstrate how Cableronx physically disconnects charging power at a preset battery threshold.
- **Scope of this Repository:** Static client-side showcase website (`src/App.jsx`, `src/components/*`, `public/*`).

---

## 2. Problem Statement and Objectives

### Problem Statement
Standard smartphone chargers continue supplying power after a battery reaches 100%, which can cause elevated temperatures, thermal stress, and accelerated battery degradation during overnight charging.

### Objectives
1. Present the overnight charging problem clearly using visual storytelling and thermal heatmap imagery (`public/phone_overheating_heatmap_1778656797359.png`).
2. Showcase the patent-applied Cableronx physical disconnect concept (`HeroSection.jsx`, `SolutionSection.jsx`, `SpecsSection.jsx`).
3. Provide a live video demonstration (`DemoSection.jsx`) and FAQ (`FAQSection.jsx`).
4. Capture visitor inquiries and partnership/bulk-order interest via `ContactSection.jsx` (Web3Forms).

---

## 3. Target Users and User Personas

| Persona | Goal | Relevant Showcase Sections |
|---|---|---|
| **Everyday Smartphone User** | Understand how to prevent overnight battery damage | `HeroSection`, `ProblemSection`, `SolutionSection`, `DemoSection` |
| **Early Adopter** | Evaluate specs, pricing (`₹3,420`), and early access | `SpecsSection`, `FAQSection`, `CTASection` |
| **Partner / Bulk Buyer** | Contact the Cableronx team for partnerships or bulk orders | `ContactSection` |

---

## 4. Functional Requirements

| ID | Requirement | Implementation Status |
|---|---|---|
| `FR-01` | Sticky navigation bar with section anchor links (`#problem`, `#solution`, `#features`, `#trust`, `#pricing`) | Implemented (`HeroSection.jsx`) |
| `FR-02` | Hero section with 3D device render, multi-LED status indicators, and Pre-Order/Early Access CTAs | Implemented (`HeroSection.jsx`) |
| `FR-03` | Problem & Solution narrative sections | Implemented (`ProblemSection.jsx`, `SolutionSection.jsx`) |
| `FR-04` | Embedded live demo video with 3-step workflow cards | Implemented (`DemoSection.jsx`) |
| `FR-05` | Features, Benefits, Technical Specs (`Snap-Core V2`), and FAQ sections | Implemented (`FeaturesSection.jsx`, `BenefitsSection.jsx`, `SpecsSection.jsx`, `FAQSection.jsx`) |
| `FR-06` | Client-side contact form submitting to Web3Forms API | Partially Implemented (`ContactSection.jsx` — uses placeholder `YOUR_ACCESS_KEY_HERE`) |
| `FR-07` | Live Pre-Order checkout / payment processing | Out of Scope / Planned |

---

## 5. Non-Functional Requirements

- **Performance:** Fast static asset delivery via Vite 8 bundling.
- **Responsiveness:** Responsive layout across desktop and mobile viewports (`index.html` viewport meta + section CSS).
- **Theming:** Olive Green (`#556B2F`) meta theme color and dark glassmorphic UI.
- **Maintainability:** Modular React components with co-located CSS files.

---

## 6. Product Scope and Limitations

- **In Scope:** Static React showcase, visual assets, embedded demo video, client-side contact form.
- **Out of Scope:** Hardware firmware, mobile app, user authentication, database persistence, and live payment processing.

---

## 7. Related Documentation

- [README.md](README.md)
- [DESIGN.md](DESIGN.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [TECH_STACK.md](TECH_STACK.md)
- [USER_FLOW.md](USER_FLOW.md)
