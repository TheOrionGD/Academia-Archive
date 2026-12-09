# Changelog

This file records meaningful changes supported by Git history or existing source evidence. No formal released version or release date is assumed.

## Unreleased — Documentation and Repository Alignment

- Replaced sparse root documentation with repository-specific architecture, API, database, workflow and acceptance references.
- Added cross-links between the root documentation set.
- Added an explicitly classified implementation status and verification section.
- Replaced the environment template with source-verified variable names and safe defaults/placeholders.

## Verified Git History

| Commit | Date | Change |
|---|---|---|
| `6a3b7a6` | 2026-12-03 | Rename project and codebase to Walmerklx |
| `6293f7d` | 2026-11-07 | Repository update |
| `6997d9e` | 2026-10-26 | Organize deliverables and root directory; attach brand logo |
| `ec4a95a` | 2026-10-26 | Add root README and configure Electron multi-format packaging |
| `b9655c6` | 2026-10-26 | Add standalone setup wizard and CLI flags |
| `b41936c` | 2026-10-25 | Add setup screen, security views and electron-builder app configuration |
| `79ea6d1` | 2026-10-25 | Add root multi-terminal PowerShell orchestrator |
| `dde040d` | 2026-10-25 | Improve backend-to-desktop orchestration and uvicorn entrypoints |
| `8ea1e3d` | 2026-10-25 | Initial project commit |

## Known Release Gaps

- No tagged release history was verified.
- No semantic product version is established across all packages.
- No migration guide or breaking-change record is confirmed.
- The desktop package declares version `1.0.0`, but it is not presented here as a verified GitHub release or changelog baseline.
