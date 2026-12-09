# UI/UX Design Documentation — Walmerklx

> Source: [SOFTWARES/WalmerklxClient/src/index.css](SOFTWARES/WalmerklxClient/src/index.css), [App.tsx](SOFTWARES/WalmerklxClient/src/App.tsx), and [Sidebar.tsx](SOFTWARES/WalmerklxClient/src/components/Sidebar.tsx).

## 1. Design philosophy

The desktop console uses a liquid-glass visual language for operational security data. The implementation emphasizes persistent navigation, explicit backend health, restrained slate surfaces, and clear crimson security alerts.

The interface must preserve the [software governance rules](SOFTWARES/rules.json): no mock or fabricated runtime security data. Missing or failed backend data is represented through explicit degradation states.

## 2. Silver/gold identity

The user-specified reference template uses silver and gold accents. The implemented desktop palette is a deeper slate/steel-blue and crimson palette; it does not contain gold as a runtime theme token. Mermaid architecture documentation uses dark slate, silver, and gold as the approved supported visual palette.

| Role | Implemented value |
|---|---|
| Gold/silver documentation border | `#C9A227` / `#C0C0C0` |
| Dark background | `#363851` |
| Dark surface | `#41445F` |
| Dark sidebar | `#2D3048` |
| Dark primary text | `#EEF0F7` |
| Dark primary/silver | `#A0ACC0` |
| Steel border | `#657691` |
| Crimson security accent | `#FB2B4A` |
| Light background | `#EEF0F7` |
| Light surface | `#FFFFFF` |
| Light text | `#363851` |
| Light steel | `#657691` |
| Success | `#10B981` dark / `#059669` light |
| Warning | `#F59E0B` dark / `#D97706` light |

## 3. Typography

- Sans-serif: Inter, with system fallbacks.
- Monospace: JetBrains Mono.
- Operational labels, identifiers and navigation use the existing component styles and monospace where defined.

## 4. Spacing and sizing

The UI uses a 4/6/8/12/16/16-pixel radius hierarchy and 8/12/16/20/40-pixel blur hierarchy. The Electron window is 1440×960 in normal mode and 1080×820 in setup mode, with desktop minimum sizes of 1100×720 and 900×660 respectively.

## 5. Component system

- `.glass-primary`
- `.glass-secondary`
- `.glass-floating`
- `.glass-interactive`
- `.glass-status`
- `.glass-overlay`
- Skeleton card, table, list, canvas and detail-panel primitives
- Degradation-state component
- Confirmation modal
- Header, sidebar and scroll-story HUD

## 6. Navigation and layouts

The normal desktop has a fixed 260-pixel left sidebar and persistent header. The main content is independently scrollable. Setup mode can run standalone and hides normal navigation.

Source-defined screens:

1. Setup
2. System Overview
3. Agent Registry
4. Agent Topology
5. Connection Manager
6. Security Policies
7. Identity & Trust
8. Adversarial Defense
9. Provenance Ledger
10. SOAR & Quarantine
11. Configuration Center
12. Audit & Flight Recorder
13. System Diagnostics
14. Settings

## 7. Interaction patterns

- Poll backend status every 12 seconds.
- Refresh on explicit operator action.
- Switch between dark and light themes through local storage.
- Submit configuration and containment operations through confirmation dialogs where required.
- Show loading skeletons while live data is loading.
- Never silently replace failed data with sample or fabricated values.

## 8. Responsive behavior

The desktop application has fixed minimum Electron dimensions and is not implemented as a mobile or responsive browser application. The renderer can operate at sizes above desktop minimum dimensions, but no tablet/mobile breakpoint behavior is verified.

## 9. Accessibility

The contract tests and governance rules specify semantic interaction, keyboard access, ARIA attributes and reduced-motion support. The source contains skeleton reduced-motion CSS and Electron navigation controls, but no separate WCAG audit or screen-reader verification is confirmed.

## 10. Existing visual references

| Asset | Purpose |
|---|---|
| [brand logo](SOFTWARES/WalmerklxClient/public/brand/logo.jpg) | Desktop emblem |
| [brand background](SOFTWARES/WalmerklxClient/public/brand/bg-liquid-glass.jpg) | Liquid-glass backdrop/banner |
| [agent architecture](walmerklx_system/ADK_Playground/docs/archi.png) | Trifecta architecture |
| [research figures](figures/) | Academic visual assets |
| [deliverable figures](DELIVERABLES/figures/) | Deliverable visual assets |

## 11. Known limitations

- No complete set of captured desktop screenshots is confirmed.
- Gold is used in documentation identity, not the existing application theme.
- No browser/mobile responsive target is verified.
- No formal accessibility audit report is available.
- Some views use backend state with explicit degradation handling rather than fabricated placeholders.

## 12. Cross-references

- [Product requirements](PRD.md)
- [Technology stack](TECH_STACK.md)
- [User flows](USER_FLOW.md)
- [Desktop source](SOFTWARES/WalmerklxClient/)
