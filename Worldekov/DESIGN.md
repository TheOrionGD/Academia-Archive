# UI/UX Design Documentation — Worldekov

## Design philosophy

The active client presents a dark, dashboard-oriented sustainability workspace. Its styles combine high-density data layouts, translucent/glass panels, role-specific pages, and green environmental accents. CSS comments and the design-system page describe multiple morphism styles; these are design-system concepts, not proof that each style is consistently applied or accessible on every route.

## Colour palette and visual identity

### Application colours found in source

The values below come from `WorldekovCLIENT/app/globals.css`.

| Token | Dark theme | Light theme | Use |
|---|---|---|---|
| Background | `#030712` | `#f8fafc` | Page background |
| Foreground | `#f8fafc` | `#0f172a` | Primary text |
| Card | `#0f172a` | `#ffffff` | Card surfaces |
| Primary/accent | `#10b981` | `#059669` | Primary controls and highlights |
| Secondary | `#1e293b` | `#f1f5f9` | Secondary surfaces |
| Border | `#334155` | `#cbd5e1` | Borders |
| Muted text | `#94a3b8` | `#475569` | Secondary text |
| Warning | `#f59e0b` | `#b45309` | Warning state |
| Danger | `#f43f5e` | `#e11d48` | Error/danger state |

### Documentation and diagram identity

Use the approved **silver/gold** palette for documentation diagrams and supported documentation visuals. This is a documentation identity and does not change or misrepresent the application's source-defined emerald palette.

| Name | Hex | Documentation use |
|---|---|---|
| Gold | `#C9A227` | Primary diagram outlines, section accents |
| Silver | `#C0C0C0` | Secondary nodes, separators, status accents |
| Warm gold | `#D4AF77` | Secondary highlight |
| Charcoal | `#414A4C` | Diagram text/surfaces |
| Ivory | `#F8F6F0` | Light diagram text/surface |

Mermaid diagrams in related documentation use these colours where supported.

## Typography

The CSS defines a Segoe UI-oriented stack: `"Segoe UI Variable Text"`, `"Segoe UI"`, and system fallbacks. Heading/display classes use `"Segoe UI Variable Display"` with Segoe UI fallbacks. Browser and platform font availability varies; no bundled font files were found in the active client.

## Spacing, sizing, and layout

The app imports Tailwind CSS v4 and primarily uses utility classes for spacing, sizing, grid, flexbox, and breakpoints. The repository does not define a separate comprehensive spacing scale or a documented design-token package. Cards commonly use rounded corners and slate borders; exact values vary by component.

## Component design and reusable patterns

Reusable UI is under `WorldekovCLIENT/components/`, including shared buttons, cards, badges, tables, panels, shells, toast feedback, and navigation. The design-system route at `/design-system` exposes style previews and interaction controls.

The design-system page lists these style concepts: glassmorphism, flat design, material design, neumorphism, claymorphism, neubrutalism, skeuomorphism, and polymorphism. The UI describes role mapping for some styles; code presence alone does not confirm deterministic mapping or complete accessibility.

## Navigation and page layouts

Next.js App Router routes are grouped by persona:

- Shared/public: landing, login, onboarding, tenant requests, help, privacy, climate.
- Household/user and student workflows.
- Department, institution, and regional administration.
- Audit, MLOps, security, and platform administration.

See [USER_FLOW.md](USER_FLOW.md) for the documented journeys and [README.md](README.md) for representative screenshots.

## Responsive design behaviour

The client uses responsive Tailwind classes (including `sm`, `md`, and other breakpoint variants). Electron's BrowserWindow is configured with a minimum size of 1024×700. Capacitor Android configuration exists and points to a web URL. There is no verified responsive test matrix, native interaction audit, offline mode, or device-specific acceptance report.

## Interaction patterns and animations

The client includes `motion`, iconography, toast messages, charts, transitions, and interactive design-system controls. The exact animation and interaction behavior differs among routes. Reduced-motion behavior and animation accessibility have not been comprehensively verified.

## Accessibility considerations

- Semantic elements and accessible labels should be verified per screen.
- `globals.css` contains a contrast-audit script reference, but this is not evidence that every state passes WCAG criteria.
- The global body style sets `user-select: none`; verify that text selection is restored in content and form contexts where needed.
- Keyboard navigation, focus visibility, screen-reader announcements, zoom, and reduced-motion behavior require systematic testing.

## Existing screenshots and design references

The following checked-in images are visual references, not proof of current runtime behavior:

- [Spatial Canvas Home](figures/B.2%20Spatial%20Canvas%20Home.png)
- [Login Page](figures/B.1%20Login%20Page.png)
- [Institution Executive Dashboard](figures/B.3%20Institution%20Executive%20Dashboard.png)
- [Department Verification Queue](figures/B.4%20Department%20Verification%20Queue.png)
- [Auditor Redacted Ledger](figures/B.5%20Auditor%20Redacted%20Ledger.png)
- [MLOps Model Registry](figures/B.6%20MLOps%20Model%20Registry%20and%20Pareto%20Curve.png)
- [Student Digital Twin Dashboard](figures/B.7%20Student%20Digital%20Twin%20Dashboard.png)
- [Household Dashboard](figures/B.8%20Household%20Dashboard.png)
- [Admin and Regional Dashboards](figures/B.9%20Admin%20and%20Regional%20Dashboards.png)
- [AI Omnibar](figures/B.10%20Groq%20AI%20Omnibar.png)

Research-result figures are also present in `figures/9.1 ML Model Performance Results.png` and `figures/9.2 Experimental Results of EcoSphere.png`; their metrics are not independently validated by this documentation.

## Known UI/UX limitations

- Screen designs and live data behavior are not consistently equivalent.
- Some views rely on seeded, local, or simulated data.
- Responsive and accessibility behavior has not been validated comprehensively.
- The design-system page's style and mapping claims exceed what can be asserted as verified application behavior.

Related implementation and status details: [PRD.md](PRD.md), [TECH_STACK.md](TECH_STACK.md), and [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md).
