# UI/UX Design Documentation

## 1. Design Philosophy

The interface uses a restrained dark desktop theme named for the project's gold/silver identity. It prioritizes status clarity, privacy explanations, and readable tables over dense decorative UI.

Related: [PRD](PRD.md), [User Flow](USER_FLOW.md), [README](README.md).

## 2. Approved Colour Palette

| Token | Value | Verified usage |
|---|---:|---|
| Main background | `#101114` | Application frames, dark table areas |
| Secondary background | `#1B1D22` | Cards and panels |
| Gold primary | `#D4AF37` | Primary actions and headings |
| Gold light | `#F2D675` | Emphasized text |
| Silver | `#C0C0C0` | Secondary actions and body text |
| Text secondary | `#92969E` | Privacy and supporting text |
| Border | `#454A4A` | Dividers and card borders |
| Success | `#4CAF83` | Successful status |
| Error | `#FF6464` | Validation and failure status |

These are derived from RGB constants in `src/MobileTrackingSystem.java`.

## 3. Typography

- Serif bold: screen titles and project identity.
- Sans-serif: labels, descriptions, buttons, and supporting text.
- Monospaced bold: IP input and coordinate-style values.

No external fonts are loaded.

## 4. Spacing and Layout

- Cards use compound borders with gold or neutral outlines.
- Main screens use `EmptyBorder` insets of 25–48 pixels.
- Module cards use a three-column `GridLayout`.
- Forms use vertical `BoxLayout` arrangements.
- Tables use 32-pixel rows and 36-pixel headers.
- Result and history screens use `BorderLayout`.

The window is bounded at 1280 × 850 or the available screen size and has a 960 × 650 minimum.

## 5. Component Patterns

- Gold primary buttons.
- Silver secondary buttons.
- Card panels with line borders.
- Alternating dark table rows.
- Gold selected table rows.
- Status labels for success and error states.
- `JFileChooser` for exports.
- Dialog boxes for export and operational errors.

## 6. Navigation

The app uses `CardLayout` with these logical screens:

1. Welcome
2. Onboarding
3. Main dashboard
4. IP input
5. IP result
6. Live location map
7. Lookup history

There is no web routing or browser navigation inside the Swing application.

## 7. Responsive Behaviour

The Java Swing window can resize. Component spacing and card content are not guaranteed to preserve the desktop layout at every small size. The minimum size limits the main layout, but no mobile, tablet, or browser-responsive UI is implemented.

## 8. Interaction and Feedback

- Network buttons are disabled during lookup.
- Status text reports processing, success, and failure.
- Invalid input is shown beside the IP input.
- Worker completion updates Swing components.
- Export operations confirm success or show an error dialog.
- Map location sharing reports accuracy or a manually selected point.

No custom animation system is implemented.

## 9. Accessibility Considerations

The implementation includes visible labels and keyboard-capable Swing controls. It does not currently implement comprehensive accessibility validation, keyboard navigation review, screen-reader labels, focus indicators beyond Swing defaults, or contrast test automation.

## 10. Existing Visual References

- [Project banner](assets/documentation/project-banner.svg) — generated identity asset.
- [Architecture diagram](assets/documentation/architecture.svg) — generated component visualization.
- [Presentation](assets/2303811710421047.ppt) — existing repository asset.
- [Previous report](assets/Old_Report.pdf) — existing repository asset.

No runtime application screenshot was found in the repository.

## 11. Known UI/UX Limitations

- Three-column dashboard layout may become cramped on the minimum window size.
- No persistent UI settings.
- No in-app localization.
- No automated UI or visual regression tests.
- Browser geolocation support depends on the external browser and operating system.
