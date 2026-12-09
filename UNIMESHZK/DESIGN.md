# Design Specification - UNIMESHZK

## 1. Design philosophy

UNIMESHZK uses a cinema-dark emergency aesthetic with a warm light palette, prominent crimson action states, and technical label typography. The mobile implementation has separate dark and light color modes and a theme store.

Related: [README](README.md), [Architecture](ARCHITECTURE.md), [Technology Stack](TECH_STACK.md).

## 2. Approved visual palette

Supported silver/gold identity tokens:
- Silver: `#C0C0C0`
- Warm gold: `#C9A227`
- Gold accent: `#D4AF77`
- Charcoal: `#414A4C`
- Warm white: `#F8F6F0`

These silver/gold tokens are used by repository documentation and supported visual elements. The mobile implementation has separate UI tokens documented below.

## 3. Mobile colour palette

### Dark palette
- Background: `#050506`
- Surface: `#0E1320`
- Primary/error: `#DC2626`
- Vivid red: `#EF4444`
- Success: `#10B981`
- Warning: `#F59E0B`
- Muted text: `#94A3B8`

### Light palette
- Background: `#FFF1F2`
- Surface: `#FFFFFF`
- Warm surface border: `#FAE4E4`
- Primary/error: `#DC2626`
- Primary dark text: `#0F172A`

Source: [Unimeshzk/src/theme/colors.ts](Unimeshzk/src/theme/colors.ts).

## 4. Typography

- **Plus Jakarta Sans:** headings and primary typography.
- **Work Sans:** body text.
- **Space Grotesk:** labels and technical/status metrics.

The source definitions include `normalize()` width scaling, an `375 px` baseline width, and named hero/headline/body/label styles.

Source: [Unimeshzk/src/theme/typography.ts](Unimeshzk/src/theme/typography.ts).

## 5. Spacing and sizing

From [Unimeshzk/src/theme/spacing.ts](Unimeshzk/src/theme/spacing.ts):
- Base: 8
- Container padding: 20
- Card padding: 16
- Stack gap: 16
- Inline gap: 12
- Border radii: 8, 12, 16, 24, and 9999
- Border widths: 0.5, 1, and 2

## 6. Components

Reusable components live under [Unimeshzk/src/components](Unimeshzk/src/components). The implementation includes UI atoms, cards, dialogs, inputs, chat, maps, and emergency controls. Component style and behavior vary by screen; no centralized Storybook or formal component registry is present.

## 7. Navigation and layouts

React Navigation provides:
- Splash and welcome/onboarding stack.
- Dashboard bottom tab.
- Safety Hub bottom tab.
- Respond bottom tab.
- History bottom tab.
- Settings bottom tab.
- Native stack screens for request, search, handshake, emergency, feedback, safety tools, and map workflows.

Source: [Unimeshzk/src/navigation/AppNavigator.tsx](Unimeshzk/src/navigation/AppNavigator.tsx).

## 8. Responsive behavior

The application is configured for React Native Android, iOS, and React Native Web. Typography scales from a 375-pixel baseline, and bottom-tab height accounts for safe-area bottom insets. Native behavior should be verified on each target device because insets, permissions, and hardware differ.

## 9. Interaction and animation

- Native stack transitions use slide, fade, and bottom-modal presentations.
- Bottom-tab icons use focused/unfocused states.
- Reanimated is configured as an animation dependency.
- Notifee and native widgets provide system-level interactions.

No universal motion-duration specification is present outside navigator/configuration values.

## 10. Accessibility

The repository contains no dedicated accessibility audit or automated accessibility test suite. Existing implementation should be reviewed for screen-reader labels, focus order, contrast, dynamic text scaling, touch target sizes, and reduced-motion behavior.

**Status:** partially implemented in source; unverified until manual or automated checks are added.

## 11. Existing visual assets

- [Mobile logo](Unimeshzk/assets/logo.png)
- [Converted logo](Unimeshzk/assets/logo_converted.png)
- [Onboarding video](Unimeshzk/assets/onbording.mp4)
- Android/iOS app-icon and bootsplash assets.

No verified application screenshot set is included. The README uses only existing logo assets and Mermaid diagrams, not invented screenshots.

## 12. Known UI/UX limitations

- The actual design system is defined across theme files and individual components, not a component catalog.
- Screenshot-based regression testing is not configured.
- Native Web behavior is not proven equivalent to Android/iOS.
- Permission-denied states vary by feature and platform.
- Emergency interactions require field testing before operational use.
