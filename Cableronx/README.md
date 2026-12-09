<table align="center" width="100%">
  <tr>
    <td align="center" style="border: 2px solid #C9A227; padding: 28px; background-color: #414A4C;">
      <h1 align="center"><strong>Cableronx</strong></h1>
      <p align="center">
        <em>Patent-Applied Smart Physical Charging Disconnect System â€” Product Showcase</em>
      </p>
    </td>
  </tr>
</table>

---

<p align="center">
  <img src="public/cableronx_hero_device_1778656769196.png" alt="Cableronx â€” Product Showcase Banner" width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-C9A227?style=flat-square" alt="License" /></a>
  <img src="https://img.shields.io/badge/Status-Patent--Applied%20Showcase-C0C0C0?style=flat-square" alt="Status" />
  <img src="https://img.shields.io/badge/Built%20With-React%2019%20%2B%20Vite%208-D4AF77?style=flat-square" alt="Technology" />
</p>

<p align="center">
  <strong>A dedicated product showcase web application for Cableronxâ€”a patent-applied smart charging hardware conceptâ€”not an established commercial product or the full embedded/hardware software.</strong>
</p>

---

## 1. Project Title and Tagline

### Cableronx

**Cableronx** is a web-based product showcase for an IoT-enabled smart physical charging disconnect system. **Important notice:** This repository represents **only a product showcase** for a **patent-applied product** (not an established commercial product, and not the complete hardware firmware, mobile companion software, or embedded control stack).

The showcase presents the Cableronx concept: a smart charging regulator designed to monitor smartphone charging and physically disconnect the power cable when a target battery level is reached, helping prevent overnight overcharging, battery swelling, and thermal stress.

**Tagline:** *Stop Damaging Your Battery Overnight.*

| Project information | Details |
|---|---|
| Project name | Cableronx |
| Project category | Static Product Showcase Web Application |
| Primary domain | Smart Charging Hardware Concept / Consumer IoT Showcase |
| Development status | Patent-Applied Product Showcase (Frontend Prototype) |
| Primary language | JavaScript (ES Modules / JSX) & CSS |
| Main framework | React 19 + Vite 8 |
| Repository | https://github.com/TheOrionGD/Cableronx.git |
| License | MIT License |

### Project identity

Unlike a full-stack e-commerce platform or an embedded firmware repository, this project is a **front-end product showcase** built to communicate the problem, proposed hardware solution, visual demo, technical specifications, and early-access/contact workflow for a patent-applied hardware innovation.

- **Primary objective:** Present the Cableronx patent-applied concept clearly to visitors, potential early adopters, and partners.
- **Intended environment:** Modern desktop and mobile web browsers.
- **Expected users:** Prospective consumers, hardware partners, reviewers, and stakeholders evaluating the Cableronx concept.

### Project objectives

1. Clearly communicate the battery degradation and overheating problem caused by prolonged overnight charging.
2. Showcase the patent-applied Cableronx physical disconnect concept through interactive sections, animations, and a live demo embed.
3. Present technical specifications, FAQs, and pre-order/early-access messaging in a cohesive, responsive interface.
4. Provide a working client-side contact form (via Web3Forms) for inquiries, partnerships, and bulk order interest.

---

## 2. Visual Showcase

### Primary application preview

![Primary application preview](public/cableronx_hero_device_1778656769196.png)

*Figure 1: 3D render of the Cableronx smart charging device with multi-LED status indicators, used in the hero section (`src/components/HeroSection.jsx`).*

### Additional visual references

| Preview | Description |
|---|---|
| ![Cableronx Hero Device](public/cableronx_hero_device_1778656769196.png) | Hero visual showcasing the Cableronx hardware concept with glowing LED indicators. |
| ![Phone Overheating Heatmap](public/phone_overheating_heatmap_1778656797359.png) | Thermal heatmap visual illustrating smartphone overheating during prolonged charging. |
| ![Cableronx Favicon](public/favicon.png) | Brand icon used for browser tab and web app metadata. |

### Architecture preview

```mermaid
flowchart TD
    A["index.html (Vite Entry)"] --> B["src/main.jsx"]
    B --> C["src/App.jsx"]
    C --> D["CyberGridBackground"]
    C --> E["HeroSection + Navbar"]
    C --> F["ProblemSection & SolutionSection"]
    C --> G["DemoSection (Google Drive Video Embed)"]
    C --> H["FeaturesSection, BenefitsSection & SpecsSection"]
    C --> I["FAQSection, ContactSection (Web3Forms) & CTASection"]
    C --> J["Footer"]
```

*Figure 2: Component architecture of the Cableronx single-page showcase application.*

### Visual asset information

- **Main interface:** Dark-themed, glassmorphic single-page layout with an animated `CyberGridBackground` and Olive Green (`#556B2F`) meta theme color.
- **Navigation:** Sticky `Navbar` inside `HeroSection.jsx` with anchor links (`#problem`, `#solution`, `#features`, `#trust`, `#pricing`) and a Pre-Order action button.
- **Primary workflow:** Visitors scroll through the narrative sectionsâ€”from problem statement to solution, live demo, specs, FAQ, and contact/CTA.
- **Responsive behavior:** Responsive CSS grid and flex layouts across sections, with mobile viewport metadata in `index.html`.
- **Design characteristics:** Custom typography (`papyrus.ttf`, `VeniteAdoremus-rgRBA.ttf`, `VeniteAdoremusStraight-Yzo6v.ttf` in `public/fonts/`), Lucide icons, and GSAP animation support.

---

## 3. About the Project

### Project overview

Cableronx is a **patent-applied** smart charging hardware concept. This repository contains **only the web showcase** for that productâ€”it is **not** an established commercial product, and it does **not** include the embedded firmware, hardware schematics, or backend e-commerce/IoT services.

The web application is built with React 19 and Vite 8 as a static client-side site. It guides visitors through the motivation behind Cableronx, how the physical disconnect mechanism works conceptually, a video demonstration, technical highlights, and a contact form.

### Problem statement

Many smartphone users leave their devices plugged in overnight. Continuous charging after reaching 100% can contribute to:

- Elevated device temperatures and thermal stress
- Accelerated lithium-ion battery degradation
- Reduced long-term battery lifespan

### Proposed solution

Cableronx proposes an IoT-enabled smart physical charging disconnect system:

1. **Set Cutoff:** The user selects a target battery percentage.
2. **Plug In:** The charger is connected as usual.
3. **Sleep Easy:** Cableronx monitors charging and physically disconnects/cuts power automatically when the target is reached.

### Target audience

| Audience | Requirement | Relevant functionality |
|---|---|---|
| Everyday smartphone users | Protect battery health during overnight charging | `HeroSection`, `ProblemSection`, `SolutionSection`, `DemoSection` |
| Early adopters & pre-order visitors | Understand specs, pricing (â‚¹3,420), and early access | `SpecsSection`, `FAQSection`, `CTASection` |
| Partners & bulk buyers | Direct communication channel for inquiries | `ContactSection` (Web3Forms + email/Instagram) |

### Project scope

**Included in the current implementation**

- Complete static React 19 + Vite 8 showcase website (`src/App.jsx` and 12+ components)
- Embedded Google Drive demo video (`DemoSection.jsx`)
- Client-side contact form powered by Web3Forms API (`ContactSection.jsx`)
- Custom fonts, hero device render, and thermal heatmap assets (`public/`)

**Partially implemented**

- Pre-order / Early Access buttons (`HeroSection.jsx`, `CTASection.jsx`) are UI call-to-action elements without a live payment/checkout backend.
- Web3Forms integration in `ContactSection.jsx` uses a placeholder `YOUR_ACCESS_KEY_HERE` that must be replaced for live form submissions.

**Outside the current implementation**

- Physical hardware firmware (`Snap-Core V2` control logic)
- Mobile companion app, IoT cloud backend, or database
- Live payment processing, user authentication, or order management

### Current implementation status

This repository is a **functional frontend showcase** of a **patent-applied product concept**. All UI sections and assets are present in `src/` and `public/`. Note that `node_modules` is not pre-installed in the workspace, so `npm install` is required before running or building locally.

---

## 4. Why This Project Matters

### Practical problem

Overnight charging is a daily habit for millions of smartphone users, yet standard chargers continue supplying power long after the battery reaches full capacity, contributing to heat buildup and long-term battery wear.

### Existing challenges

1. **Continuous Trickle/Overnight Charging:** Standard USB adapters do not physically disconnect power once a phone hits 100%.
2. **Thermal Stress:** Prolonged charging generates excess heat, as illustrated in the project's thermal heatmap visual.
3. **Software-Only Limits:** Software-based charging limits vary by device OS and do not physically isolate the power line.

### Project approach

The Cableronx showcase communicates a hardware-first approach: combining intelligent monitoring with **automatic physical disconnection** (`Snap-Core V2` concept) and multi-LED status indicators (Charged, Monitoring, Alert).

### Expected benefits

| Area | Expected benefit | Implementation evidence |
|---|---|---|
| Battery longevity | Reduced overnight degradation | `HeroSection.jsx`, `BenefitsSection.jsx`, `SpecsSection.jsx` |
| Safety & thermal control | Physical power cutoff to prevent overheating | `ProblemSection.jsx`, `SolutionSection.jsx`, `public/phone_overheating_heatmap_1778656797359.png` |
| User awareness | Clear 3-step workflow and live demo | `DemoSection.jsx`, `FAQSection.jsx` |

### Limitations and practical considerations

- This repository is **strictly a showcase website** for a patent-applied product, not a shipping consumer product or full software suite.
- No backend server, database, or hardware communication layer exists in this codebase.

---

## 5. Key Features

### Feature 01 â€” Animated Hero & Multi-LED Status Showcase

**Purpose:** Introduce the Cableronx patent-applied concept and primary value proposition immediately on load.

**Description:** Displays the sticky navigation bar, headline ("Stop Damaging Your Battery Overnight."), pre-order/early-access CTAs, multi-LED status indicator strip (green, cyan, orange), and 3D device render.

**How it works:**

1. Renders `Navbar` with scroll-aware styling (`window.scrollY > 30`).
2. Displays the hero badge, headline, and CTA buttons.
3. Renders the 3D device image from `/cableronx_hero_device_1778656769196.png`.

**Technical implementation:** `src/components/HeroSection.jsx`, `src/components/HeroSection.css`, `lucide-react` icons.

**User benefit:** Immediate visual understanding of the product concept and status indicators.

**Implementation status:** `IMPLEMENTED_AND_VERIFIED` (UI showcase)

### Feature 02 â€” Interactive Live Demo Section

**Purpose:** Show Cableronx in action via an embedded video player and 3-step workflow cards.

**Description:** Embeds a Google Drive preview video alongside three numbered step cards: *1. Set Cutoff*, *2. Plug In*, *3. Sleep Easy*.

**How it works:**

1. Renders an `<iframe>` pointing to the Google Drive demo video preview.
2. Displays three glassmorphic indicator cards explaining the user flow.

**Technical implementation:** `src/components/DemoSection.jsx`, `src/components/DemoSection.css`.

**User benefit:** Lets visitors see the prototype/concept in action without leaving the page.

**Implementation status:** `IMPLEMENTED_AND_VERIFIED`

### Feature 03 â€” Technical Specs & Performance Visual

**Purpose:** Highlight the hardware concept's power delivery, safety rating, battery health focus, and `Snap-Core V2` control chip.

**Description:** Lists four core specification cards alongside an animated pulse-ring visual card showing efficiency and reliability bars.

**How it works:**

1. Maps over a `specs` array with `lucide-react` icons (`Zap`, `Shield`, `Battery`, `Cpu`).
2. Renders a visual core with animated pulse rings and progress bars.

**Technical implementation:** `src/components/SpecsSection.jsx`, `src/components/SpecsSection.css`.

**User benefit:** Provides a structured overview of the proposed hardware capabilities.

**Implementation status:** `IMPLEMENTED_AND_VERIFIED`

### Feature 04 â€” Contact Form & Direct Channels

**Purpose:** Enable visitors, partners, and bulk buyers to reach the Cableronx team.

**Description:** Provides a controlled React form (`name`, `email`, `message`) integrated with the Web3Forms API, plus direct email (`cableronx@gmail.com`) and Instagram (`@cableronx_official`) links.

**How it works:**

1. Validates non-empty `name`, `email`, and `message` fields.
2. Sends a `POST` request to `https://api.web3forms.com/submit`.
3. Displays loading, success, or error feedback states.

**Technical implementation:** `src/components/ContactSection.jsx`, `src/components/ContactSection.css`.

**User benefit:** Allows direct inquiries without requiring a custom backend server.

**Implementation status:** `IMPLEMENTED_NOT_FULLY_VERIFIED` (requires replacing `YOUR_ACCESS_KEY_HERE` with a valid Web3Forms key)

### Feature inventory

| Feature | Module | Status | Verification evidence |
|---|---|---|---|
| CyberGrid animated background | `src/components/CyberGridBackground.jsx` | Implemented | Verified in `src/App.jsx` |
| Hero & scroll-aware Navbar | `src/components/HeroSection.jsx` | Implemented | Verified in `src/components/HeroSection.jsx` |
| Problem & Solution sections | `ProblemSection.jsx`, `SolutionSection.jsx` | Implemented | Verified in `src/App.jsx` |
| Live Demo video embed | `src/components/DemoSection.jsx` | Implemented | Verified in `src/components/DemoSection.jsx` |
| Features, Benefits & Specs | `FeaturesSection.jsx`, `BenefitsSection.jsx`, `SpecsSection.jsx` | Implemented | Verified in `src/App.jsx` |
| FAQ & CTA sections | `FAQSection.jsx`, `CTASection.jsx` | Implemented | Verified in `src/App.jsx` |
| Web3Forms Contact section | `src/components/ContactSection.jsx` | Implemented (placeholder key) | Verified in `src/components/ContactSection.jsx` |

---

## 6. How It Works

### System execution overview

The application is a client-side Single Page Application (SPA) bundled by Vite. `index.html` loads `/src/main.jsx`, which mounts `App` into `#root`. `App.jsx` composes `CyberGridBackground`, `<main>` (containing all 10 content sections), and `Footer`.

### Primary execution lifecycle

```mermaid
flowchart TD
    A["Browser loads index.html"] --> B["Mount src/main.jsx"]
    B --> C["Render App.jsx"]
    C --> D["Initialize CyberGridBackground & Scroll Listeners"]
    D --> E["User Scrolls / Interacts with Sections"]
    E --> F["Contact Form Submission"]
    F --> G["POST to Web3Forms API"]
    G --> H["Display Success or Error State"]
```

### Request processing

1. **Input:** User navigation clicks, scroll events, or contact form input (`name`, `email`, `message`).
2. **Validation:** `ContactSection.jsx` checks that `form.name`, `form.email`, and `form.message` are non-empty before submitting.
3. **Processing:** `fetch("https://api.web3forms.com/submit", { method: "POST", ... })` submits the payload.
4. **Persistence:** None locally; handled externally by Web3Forms.
5. **Response:** JSON response from Web3Forms (`result.success`) updates React state (`submitted` or `error`).
6. **Error handling:** `try/catch` catches network failures and displays `'Failed to connect. Please check your internet.'`.

---

## 7. Technology Stack

### Technology overview

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Language | JavaScript (ES Modules / JSX) | ES2020+ | Application logic and React components |
| Frontend | React / React DOM | `^19.2.4` | Component-based UI rendering |
| Build Tool | Vite | `^8.0.1` | Development server and production bundler |
| Animation | GSAP | `^3.15.0` | Motion and animation effects |
| Icons | Lucide React | `^1.14.0` | UI iconography |
| Linting | ESLint | `^9.39.4` | Code quality and React hooks linting |
| External API | Web3Forms | REST | Client-side contact form submission |

### External integrations

| Integration | Purpose | Connection method | Status |
|---|---|---|---|
| Web3Forms | Contact form email delivery | `fetch` POST to `https://api.web3forms.com/submit` | Configured (needs access key) |
| Google Drive | Demo video playback | `<iframe>` embed in `DemoSection.jsx` | Active URL |

---

## 8. Application Preview

### Interface overview

The application is structured as a continuous vertical showcase with a dark cyber-grid backdrop:

- **Hero & Navbar:** Sticky top navigation + hero headline, pre-order CTA (`â‚¹3,420`), multi-LED strip, and 3D device render.
- **Problem & Solution:** Explains overnight charging damage (with thermal heatmap) and the physical disconnect solution.
- **Demo, Features, Benefits & Specs:** Embedded video demo, feature cards, benefits, and `Snap-Core V2` technical specs.
- **FAQ, Contact, CTA & Footer:** Frequently asked questions, Web3Forms contact form, final call-to-action, and footer.

---

## 9. Getting Started

### Prerequisites

| Requirement | Minimum version | Purpose |
|---|---|---|
| Node.js | 18+ (recommended for Vite 8 / React 19) | JavaScript runtime |
| npm | 9+ | Package installation and script execution |

### Clone the repository

```bash
git clone https://github.com/TheOrionGD/Cableronx.git
cd Cableronx
```

### Install dependencies

```bash
npm install
```

### Environment configuration

No environment variables are required by default (see `.env.example`). To enable live contact form submissions, replace `YOUR_ACCESS_KEY_HERE` in `src/components/ContactSection.jsx` with your Web3Forms access key.

### Start the development environment

```bash
npm run dev
```

### Build the application

```bash
npm run build
```

### Run linting

```bash
npm run lint
```

### Preview production build

```bash
npm run preview
```

---

## 10. How to Use

### Initial access

1. Start the dev server with `npm run dev` and open the local URL shown in the terminal.
2. Scroll through the landing page or use the top navigation links (`Problem`, `Solution`, `Features`, `About`, `Pricing`) to jump to specific sections.
3. Watch the embedded demo video in the **Live Demo** section.
4. Use the **Contact** section to send an inquiry (once a Web3Forms access key is configured).

---

## 11. Project Highlights

- **Patent-Applied Product Showcase:** Dedicated presentation of a hardware innovation prior to commercial establishment.
- **Modern React 19 + Vite 8 Stack:** Fast development and bundling with minimal dependencies.
- **Zero-Backend Contact Workflow:** Uses Web3Forms for serverless form handling.
- **Custom Visual Identity:** Custom fonts (`Papyrus`, `VeniteAdoremus`), `CyberGridBackground`, and Olive Green (`#556B2F`) theme metadata.

---

## 12. Technical Overview

### Project structure

```text
Cableronx/
â”‚
â”œâ”€â”€ public/
â”‚   â”œâ”€â”€ fonts/
â”‚   â”‚   â”œâ”€â”€ papyrus.ttf
â”‚   â”‚   â”œâ”€â”€ VeniteAdoremus-rgRBA.ttf
â”‚   â”‚   â””â”€â”€ VeniteAdoremusStraight-Yzo6v.ttf
â”‚   â”œâ”€â”€ cableronx_hero_device_1778656769196.png
â”‚   â”œâ”€â”€ favicon.png
â”‚   â””â”€â”€ phone_overheating_heatmap_1778656797359.png
â”‚
â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ components/
â”‚   â”‚   â”œâ”€â”€ BenefitsSection.jsx / .css
â”‚   â”‚   â”œâ”€â”€ ContactSection.jsx / .css
â”‚   â”‚   â”œâ”€â”€ CTASection.jsx / .css
â”‚   â”‚   â”œâ”€â”€ CyberGridBackground.jsx / .css
â”‚   â”‚   â”œâ”€â”€ DemoSection.jsx / .css
â”‚   â”‚   â”œâ”€â”€ FAQSection.jsx / .css
â”‚   â”‚   â”œâ”€â”€ FeaturesSection.jsx / .css
â”‚   â”‚   â”œâ”€â”€ Footer.jsx / .css
â”‚   â”‚   â”œâ”€â”€ HeroSection.jsx / .css
â”‚   â”‚   â”œâ”€â”€ Navbar.jsx / .css
â”‚   â”‚   â”œâ”€â”€ ProblemSection.jsx / .css
â”‚   â”‚   â”œâ”€â”€ SolutionSection.jsx / .css
â”‚   â”‚   â””â”€â”€ SpecsSection.jsx / .css
â”‚   â”œâ”€â”€ App.jsx / .css
â”‚   â”œâ”€â”€ index.css
â”‚   â””â”€â”€ main.jsx
â”‚
â”œâ”€â”€ .env.example
â”œâ”€â”€ eslint.config.js
â”œâ”€â”€ index.html
â”œâ”€â”€ LICENSE
â”œâ”€â”€ package.json
â”œâ”€â”€ vite.config.js
â””â”€â”€ README.md
```

---

## 13. Security and Reliability

- **Static Client-Side Architecture:** No server-side attack surface or database credentials in the repository.
- **Form Validation:** Basic client-side required-field checks in `ContactSection.jsx`.
- **Known Limitations:** The Web3Forms `access_key` is currently a placeholder (`YOUR_ACCESS_KEY_HERE`), and there is no backend rate-limiting or CAPTCHA configured beyond what Web3Forms provides.

---

## 14. Testing and Deployment

- **Linting:** Configured via `eslint.config.js` (`npm run lint`).
- **Automated Tests:** No unit or end-to-end test suite is currently configured in `package.json`.
- **Deployment:** Can be deployed as a static site (`npm run build` outputs to `dist/`) on any static host (e.g., Vercel, Netlify, GitHub Pages).

---

## 15. Future Improvements

1. **Live Pre-Order / Checkout Integration:** Connect the Pre-Order and Early Access buttons to a payment or waitlist backend.
2. **Automated Testing:** Add Vitest / React Testing Library tests for form validation and component rendering.
3. **Environment-Based Web3Forms Key:** Move the Web3Forms access key to `import.meta.env.VITE_WEB3FORMS_KEY`.

---

## 16. Skills Demonstrated

| Skill | Application in this project | Evidence |
|---|---|---|
| React 19 Component Architecture | Modular section-based SPA | `src/App.jsx`, `src/components/*.jsx` |
| Modern CSS & Responsive Design | Glassmorphism, cyber grid, custom fonts | `src/index.css`, `src/components/*.css` |
| API Integration | Serverless contact form via Web3Forms | `src/components/ContactSection.jsx` |
| Build & Tooling | Vite 8 + ESLint 9 configuration | `package.json`, `vite.config.js`, `eslint.config.js` |

---

## 17. Author Profile

### Project author

**Godfrey T R (TheOrionGD)**

Creator and maintainer of the Cableronx showcase repository.

### Profiles

- GitHub: [https://github.com/TheOrionGD](https://github.com/TheOrionGD)
- LinkedIn: [https://www.linkedin.com/in/theoriongd/](https://www.linkedin.com/in/theoriongd/)

### Repository contributors

- **Hari prakash**
- **Kamalesh**
- **Kumar Kabilesh**
- **Jeshma**

---

## 18. License and Acknowledgements

### License

This project is distributed under the **MIT License**.

See the [LICENSE](LICENSE) file for complete licensing terms.

### Third-party acknowledgements

| Resource | Purpose | Attribution or license |
|---|---|---|
| React & React DOM | UI rendering library | MIT License |
| Vite | Frontend build tool | MIT License |
| GSAP | Animation library | GreenSock Standard License |
| Lucide React | Icon library | ISC License |
| Web3Forms | Contact form submission API | Third-party service |

### Final note

This repository is **solely a web showcase** for **Cableronx**, a **patent-applied** smart charging product concept. It is not an established commercial product and does not represent the complete hardware or embedded software system.

---

<p align="center">
  <sub>Powered by React 19, Vite 8, GSAP &amp; Lucide React Â· Developed and maintained by <a href="https://github.com/TheOrionGD">TheOrionGD</a></sub>
</p>

<p align="center">
  <sub>Part of TheOrionGD Product Line Â· Cableronx</sub>
</p>

---

## Academic Course Context

This project was built for the following academic course/milestone:

| Field | Details |
|---|---|
| **Semester** | SEM-6 |
| **Course Code** | `EDC1387` |
| **Course Name** | Business Scaling, Marketing and Finance |
| **Credits** | 3 |
| **Result / Status** | A+ (Pass) |

---

## 19. Academic Course Mapping

This project was developed as part of the academic coursework undertaken during the Bachelor of Engineering in Computer Science and Engineering.

| Academic Detail | Information |
|---|---|
| Semester | SEM-6 |
| Course Code | EDC1387 |
| Course Name | Business Scaling, Marketing and Finance |
| Project Directory | Cableronx |

### Academic Context

Cableronx connects to **Business Scaling, Marketing and Finance (`EDC1387`)** by serving as a dedicated product showcase and market-positioning web application for a patent-applied smart physical charging disconnect concept, communicating value propositions, pricing (`â‚¹3,420`), FAQs, and early-access/partner inquiry workflows.

### Concepts Applied

- Product Positioning and Value Proposition Communication (problem/solution narrative and thermal battery-health visuals)
- Go-to-Market Showcase Design (technical specifications, pricing presentation, and pre-order/early-access messaging)
- Lead Capture and Partner Inquiry Workflow (client-side contact form integration via Web3Forms)
