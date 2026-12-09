# UI/UX Design — Scholragx

## 1. Design philosophy

Scholragx uses a futuristic, glass-style research workspace: clear document density, strong contrast, compact navigation, and direct feedback for long-running document operations.

The documented visual identity uses silver for neutral surfaces and gold for emphasis. The implemented CSS currently uses cyan/blue accents and dark/light modes; cyan/blue implementation is not replaced by this documentation.

## 2. Approved identity colours

| Role | Silver/gold identity | Existing implementation |
|---|---|---|
| Primary accent | Gold `#D4AF37` | Electric cyan `#00F2FF` / blue `#0077B6` |
| Neutral base | Silver `#C0C0C0` | Slate and white surfaces |
| Deep base | Charcoal `#111827` | `#02040A` dark background |
| Light base | `#F8FAFC` | Light background |

These values are documentation/diagram guidance. They describe no new runtime feature.

## 3. Typography

- Interface: Inter.
- Code and technical labels: JetBrains Mono.
- Font imports are external Google Fonts dependencies.
- The Tailwind theme defines sans and monospace font stacks.

## 4. Layout and spacing

- Responsive application shell with sidebar and mobile drawer.
- Compact mode toggled through application state.
- Card-based surfaces with backdrop/glass treatment.
- Tailwind’s radius and spacing utilities provide the layout system.
- Dark mode is the persisted default in the Zustand store.

## 5. Components

Reusable patterns include:

- Application layout and navigation.
- Startup loader.
- Document cards/list views.
- Upload modal and drag/drop flows.
- Search result cards.
- Chat message and citation surfaces.
- Settings panels.
- Toast notifications via Sonner.

## 6. Navigation

Public routes:

- `/`
- `/system`
- `/documentation`
- `/documentation/:docId`

Application routes:

- `/dashboard`
- `/documents`
- `/collections`
- `/search`
- `/chat`
- `/compare`
- `/analytics`
- `/analytics/:documentId`
- `/insights/:documentId`
- `/tags`
- `/settings`

Unknown routes return to `/`.

## 7. Responsive behaviour

- Desktop uses the application sidebar.
- Mobile uses a drawer pattern.
- Suspense and route-level lazy loading reduce initial bundle work.
- Breakpoint behaviour should be verified visually; no formal multi-device test suite is present.

## 8. Interaction patterns

- Zustand persists theme, language, compact mode, sessions, and active collection.
- Axios handles API requests.
- Framer Motion provides animation.
- React Query is installed and can support server-state patterns.
- React Hook Form and Zod are dependencies for forms where used.

## 9. Accessibility

The codebase uses semantic HTML and keyboard-friendly controls in several components, but the following are not verified:

- WCAG contrast compliance.
- Full keyboard navigation.
- Screen-reader labels across every control.
- Automated axe testing.
- Caption and reduced-motion requirements.

## 10. Existing references

Existing UI assets and presentation materials are under [Docs](Docs/) and `frontend/public/Docs/`. Several files in `Docs/` may be missing from the current working tree; use Git or the repository listing rather than assuming their contents.

## 11. Known limitations

- UI text and feature status contain legacy inconsistencies in older screens.
- No visual regression suite is configured.
- Some default collection values appear seeded only in frontend state.
- External font loading depends on network availability.

Related files: [PRD](PRD.md), [User Flow](USER_FLOW.md), [Architecture](ARCHITECTURE.md).
