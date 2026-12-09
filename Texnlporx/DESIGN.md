# UI/UX Design — Texnlporx

## Design principles

The implemented browser page uses a dark, decorative landing-page layout with glass-like cards, gradients, and an interactive terminal-style simulation. It is a static demonstration, not a workflow connected to the Python analyzer. Keep demonstration content visibly distinct from real analysis.

## Palette

The visual palette requested for documentation diagrams and supported documentation visuals is the silver/gold scheme already used by the original architecture diagram:

| Role | Color |
|---|---|
| Silver stroke | `#C0C0C0` |
| Gold accent | `#D4AF77` |
| Dark slate | `#414A4C` |
| Warm light | `#F8F6F0` |

Diagrams in this documentation use these colors. The current website has a different implemented palette (near-black background, blue/purple accents, and teal highlights in `web_gui/style.css`); this documentation does not silently claim the website was redesigned.

## Typography, spacing, and layout

The stylesheet imports Outfit for general text and JetBrains Mono for terminal text, with generic sans-serif/monospace fallbacks in applicable rules. Layout uses percentage horizontal padding, a centered container capped at 1200px, CSS grid/flex layouts, and section/card spacing defined directly in `style.css`. There is no separate token system or design component library.

## Components and navigation

The page contains a sticky disclaimer banner and navigation links to About, Features, Tech Stack, and Simulation sections; a hero area with illustrative floating cards; feature cards; a simulated terminal input; and a footer. Styling is implemented as page-level HTML and CSS rather than a reusable frontend framework.

## Responsive behavior and interaction

At widths up to 900px, the hero stacks vertically and the two-column content grid becomes one column. At widths up to 768px, navigation links are hidden and section padding decreases. Enter in the simulation input prints hard-coded demonstration results after a delay and creates another input. It does not invoke Python or validate those results against the submitted text.

CSS includes hover transitions, floating-card and background animations, and a hero entrance animation. No reduced-motion preference handling was found.

## Accessibility and known limitations

The document sets a language and viewport, uses semantic section/header/nav/footer elements, and uses a native text input. The simulation input has no associated visible label, and the navigation is hidden on small screens without an alternative menu. Color contrast, keyboard-only behavior across browsers, screen-reader announcements, and reduced-motion behavior have not been formally tested. These are known areas for review, not verified accessibility compliance.

## Assets and references

`logo.png` is referenced as the page favicon. No screenshots or formal external design reference set are present in the repository. The sample values displayed in static cards and simulated analysis are illustrative, not calculated output.

Related: [README](README.md) · [Product requirements](PRD.md) · [Architecture](ARCHITECTURE.md) · [User flows](USER_FLOW.md)
