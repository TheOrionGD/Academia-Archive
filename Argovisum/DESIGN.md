# Design Specification — Argovisum

## 1. Design Philosophy

Argovisum uses a dark-first **Argovisum Spatial Design System** (`app/src/main/java/com/idianfuture/argovisum/ui/theme/Color.kt` and `Theme.kt`) tailored for Augmented Reality overlays and high-contrast developer/student readability.

## 2. Color Palette

Verified from `Color.kt`:

| Token | Hex | Role |
|---|---|---|
| `CyanNeon` | `#00DAF3` | Primary Electric Cyan accent |
| `MagentaNeon` | `#CDBDFF` | Secondary Neon Violet |
| `PurpleNeon` | `#9070FF` | Tertiary Vibrant Purple-Violet |
| `GoldenYellow` | `#FFD700` | Badge and achievement highlights |
| `LimeGreen` / `SuccessGreen` | `#22EF7E` | Success states |
| `OrangeNeon` | `#FF6B00` | Warnings |
| `ErrorRed` | `#FFA8A8` | Error states |
| `DarkBG` | `#131318` | Primary dark background |
| `DarkerBG` | `#0E0E13` | Lowest surface container |
| `SurfaceDark` | `#1F1F25` | Standard surface container |
| `SurfaceDarkHigh` | `#2A292F` | Elevated surface container |
| `TextWhite` | `#E4E1E9` | Primary text on dark |
| `TextGray` | `#BAC9CC` | Secondary text on dark |
| `TextDarkGray` | `#849396` | Outline / muted text |
| `LightBG` / `LightSurface` / `LightText` | `#F5F7FA` / `#FFFFFF` / `#1A1F3A` | Light theme fallback |

## 3. Typography & Theme

- Defined in `Type.kt` and applied via `ArgovisumTheme(darkTheme, dynamicColor = false)` in `Theme.kt`.
- Material 3 `darkColorScheme` and `lightColorScheme` are configured; `dynamicColor` is disabled by default to preserve the Spatial Design System palette.

## 4. Key UI Screens

- `ARVisualizerScreen.kt`: Full-screen ARCore/SceneView spatial canvas.
- `CodeTracerScreen.kt`: Step-by-step code execution and state inspection.
- `AlgorithmComparisonScreen.kt`: Side-by-side complexity and behavior comparison.
- `FormulaOverlayScreen.kt`: Mathematical Big-O formula overlay.
- `CodeSandboxScreen.kt`: Interactive custom input sandbox.
- `DiagnosticsScreen.kt`: Runtime telemetry and diagnostics.
- `SessionSummaryScreen.kt` & `FarewellScreen.kt`: Session completion and exit screens.
