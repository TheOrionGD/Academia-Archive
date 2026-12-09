# Development Task Tracking

## Status Definitions

- **Completed:** present and source/build verified.
- **Implemented/Unverified:** present but external runtime or host behavior was not verified.
- **Pending:** not found in the repository.
- **Known defect:** source indicates a problem, or no test evidence exists.

## Completed Tasks

| Task | Evidence | Status |
|---|---|---|
| Create Swing welcome and onboarding screens | `src/MobileTrackingSystem.java` | Completed |
| Build dashboard navigation | `src/MobileTrackingSystem.java` | Completed |
| Validate IPv4 and IPv6 | `IPV4_PATTERN`, `Inet6Address` | Completed |
| Retrieve public IP metadata | `fetchIpMetadata()` | Implemented/Unverified externally |
| Detect local network interfaces | `getDeviceIpAddresses()` | Completed |
| Display metadata tables | `displayIpResults()` | Completed |
| Maintain session lookup history | `lookupHistory` | Completed |
| Export PNG, CSV, and JSON | Export methods | Completed |
| Add loopback Leaflet map | `/map` and `/location` contexts | Implemented/Unverified externally |
| Add loopback location validation | `handleLocationPost()` | Completed |
| Compile Java source | `javac` verification | Completed |

## In Progress

No active task state or issue tracker is represented in the repository.

## Pending Tasks

| Priority | Task | Dependency | Status |
|---|---|---|---|
| High | Add automated unit tests | Test framework/build decision | Pending |
| High | Add automated loopback security tests | Test framework | Pending |
| Medium | Add Maven or Gradle build | Build tooling decision | Pending |
| Medium | Package a runnable JAR | Build tooling decision | Pending |
| Medium | Add CI compilation workflow | Build descriptor | Pending |
| Low | Add runtime screenshots | Application execution in target environment | Pending |
| Low | Add optional persistent history | Storage design decision | Pending |

## Known Bugs and Defects

No runtime bug report or issue tracker is included. The custom JSON parser is limited by its hand-written top-level parsing and may not fully handle nested provider structures. This is technical debt, not a confirmed provider defect.

## Technical Debt

- Single 1300-line Java source file.
- Custom JSON parser instead of a JSON library.
- No build manifest or declared dependency versions.
- No test suite.
- No persistent storage abstraction.
- No accessibility test coverage.
- No screenshot or UI visual regression process.

## Feature Status

| Feature | Status |
|---|---|
| IP lookup | Implemented / external availability unverified |
| Local IP detection | Implemented |
| Map | Implemented / browser availability unverified |
| Session history | Implemented |
| Exports | Implemented |
| Authentication | Out of scope/not implemented |
| Database | Out of scope/not implemented |
| Mobile app | Out of scope/not implemented |

## Suggested Next Actions

1. Add JUnit and a build manifest.
2. Extract address validation and provider parsing for testability.
3. Add loopback endpoint tests.
4. Verify ipwho.is in a live environment.
5. Capture runtime screenshots locally.
6. Package a JAR.
