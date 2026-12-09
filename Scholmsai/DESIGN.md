# UI/UX Design Documentation

## Design philosophy

Scholmsai uses dashboard-oriented, card-based interfaces with role-specific views, modal workflows, and utility-class styling. The implementation currently mixes emerald, rose, gray, indigo, and dark-mode utility classes rather than a centralized design system.

Related: [README](README.md) | [User Flows](USER_FLOW.md) | [Architecture](ARCHITECTURE.md)

## Visual identity

The approved gold/silver identity is used for documentation and supported visual elements. The application itself uses its existing emerald/green visual language.

| Role | Colour | Usage |
|---|---|---|
| Gold | `#C9A227` | Project branding and primary document accents |
| Light gold | `#D4AF77` | Secondary highlight |
| Silver | `#C0C0C0` | Status and neutral accents |
| Graphite | `#414A4C` | Header and dark neutral surface |
| Existing UI emerald | `#059669` / `#10b981` | Current application primary colours |
| Existing UI rose | `#f43f5e` | Alert and support accents |

## Typography

The source uses browser/system sans-serif defaults and utility classes for font weight, size, tracking, and uppercase text. There is no local font package or verified custom font family.

## Layout system

- Container: `container mx-auto`
- Horizontal padding: utility-based `px-*`
- Vertical spacing: utility-based `py-*` and `gap-*`
- Cards: rounded surfaces with borders and shadow utilities
- Dashboards: responsive CSS Grid and Flexbox utilities
- Modals: fixed overlays with centered content

## Component patterns

| Pattern | Implementation |
|---|---|
| Role dashboards | `StudentDashboard`, `InstructorDashboard`, `AdminDashboard` |
| Course cards | `CourseCard.tsx` |
| Detail views | `CourseDetail.tsx`, `InstructorCourseDetail.tsx` |
| Dialogs | Profile, preferences, support, certificate, legal, create/edit course |
| Chat | `ChatWindow.tsx` |
| Voice assistant | `AIVoiceAssistant.tsx` |
| Charts | Recharts components in `AdminDashboard` |

## Navigation

The landing page leads to login or registration. The header provides profile, preferences, dark mode, server status, support, and logout controls. Students use course, chat, insight, and leaderboard tabs. Instructors use course and message tabs. Administrators use analytics, users, courses, and messages tabs.

## Responsive behavior

Responsive utility classes include `sm`, `md`, `lg`, `xl`, and `2xl` breakpoints. There is no repository screenshot or browser test confirming layout at every breakpoint.

## Interaction and animation

- Dark/light mode toggles immediately add or remove the `dark` class.
- Cards and buttons use active, hover, transition, and shadow utility states.
- Chat panels scroll to recent messages.
- Loading states exist for AI recommendation, insight, report, and voice operations.
- Certificate and support modals use local component state.

## Accessibility

Basic form labels and semantic buttons exist. The repository does not include automated accessibility testing. Some icon-only or decorative UI elements may require additional accessible names and keyboard verification.

## Existing visual assets

| Asset | Location | Status |
|---|---|---|
| Application logo | [public/LOGO .png](public/LOGO%20.png) | Existing |
| Root duplicate logo | Removed from root during cleanup | No longer a repository asset |
| Application screenshots | None | Not present |
| Architecture diagrams | Mermaid in documentation | Generated documentation, not source asset |

## Known UI/UX limitations

- Tailwind is loaded through the CDN in `index.html`; no local Tailwind build dependency is declared.
- Registration and login lack server-side password security.
- The login page's "GDPR Compliant" and "256-bit AES" labels are presentation text, not evidence of implemented controls.
- No automated responsive or accessibility tests are configured.
- No central theme/token file defines the gold/silver identity or existing emerald palette.
