<table align="center" width="100%">
  <tr>
    <td align="center" style="border: 2px solid #C9A227; padding: 28px; background-color: #414A4C;">
      <h1 align="center"><strong>Mobitraxv â€” Mobile Tracking System</strong></h1>
      <p align="center">
        <em>A Java desktop application for IP metadata lookup and opt-in browser geolocation.</em>
      </p>
    </td>
  </tr>
</table>

---

<p align="center">
  <img src="assets/documentation/project-banner.svg" alt="GODFREY â€” Mobile Tracking System Project Banner" width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-C9A227?style=flat-square" alt="License: MIT" /></a>
  <img src="https://img.shields.io/badge/Status-Semester%20Project-C0C0C0?style=flat-square" alt="Status: Semester Project" />
  <img src="https://img.shields.io/badge/Built%20With-Java-D4AF77?style=flat-square" alt="Built with Java" />
</p>

<p align="center">
  <strong>Explore public IP metadata, identify local interface addresses, and share a location interactively without covert tracking.</strong>
</p>

---

## 1. Project Title and Tagline

### GODFREY â€” Mobile Tracking System

GODFREY is a Java desktop semester project that combines public IP metadata lookup with an opt-in OpenStreetMap experience. It presents information in a custom Swing interface instead of acting as a hidden tracking system.

The project addresses a practical learning problem: users need to understand what network information an IP lookup can reveal, how IPv4 and IPv6 addresses are detected locally, and how browser geolocation permission differs from automated device tracking.

**Tagline:** IP intelligence and opt-in geolocation through a responsible desktop interface.

| Project information | Details |
|---|---|
| Project name | GODFREY â€” Mobile Tracking System |
| Project category | Java desktop application |
| Primary domain | Network information and geolocation demonstration |
| Development status | Implemented semester project |
| Primary language | Java |
| Main framework | Java Swing |
| Repository | https://github.com/TheOrionGD/Mobitraxv |
| License | MIT |

### Project identity

The application is intentionally scoped around network metadata and explicit user consent. It does not claim to locate a mobile phone without participation, discover nearby devices, or identify a person from an IP address.

Its primary objective is to give a student or technical user a local desktop interface for validating and retrieving IPv4 or IPv6 metadata, inspecting active network-interface addresses, opening an interactive Leaflet map, and exporting lookup results.

The repository is a desktop application rather than a web application, mobile application, backend service, or library.

### Project objectives

1. Validate IPv4 and IPv6 input and communicate lookup errors clearly.
2. Retrieve public network metadata through the ipwho.is HTTPS service.
3. Detect active, non-loopback IPv4 and IPv6 addresses on the local computer.
4. Provide an opt-in OpenStreetMap workflow and session-only lookup history.

---

## 2. Visual Showcase

### Primary application preview

![Primary application preview](assets/documentation/project-banner.svg)

*Figure 1: Verified project identity and technical theme for the Java desktop application.*

### Additional visual references

| Preview | Description |
|---|---|
| ![Project banner](assets/documentation/project-banner.svg) | The repository's generated visual banner for the project name and technology theme |
| [Architecture diagram](assets/documentation/architecture.svg) | A verified component-level diagram based on the Java source |
| [Project presentation](assets/2303811710421047.ppt) | Existing presentation asset in the repository |
| [Existing project report](assets/Old_Report.pdf) | Previous report asset retained as repository reference material |

### Architecture preview

![System architecture](assets/documentation/architecture.svg)

*Figure 2: Component interaction in the desktop client, local services, and external providers.*

> Note: The repository contains no captured application screenshots. The banner and architecture assets above are original documentation visuals based on the implementation; they are not presented as screenshots of a runtime session.

### Visual asset information

- Main interface: Custom dark Java Swing cards and tables using gold, silver, and charcoal colors.
- Navigation: Welcome screen, four-step onboarding, main dashboard, IP tools, map, results, and history panels.
- Primary workflow: Validate an address, retrieve metadata, display a table, then optionally export or copy results.
- Responsive behavior: Swing window resizing is supported with a 960 Ã— 650 minimum or a 1280 Ã— 850 screen-limited maximum.
- Design characteristics: Serif headings, monospaced IP values, dark panels, bordered cards, and gold/silver actions.

---

## 3. About the Project

### Project overview

Mobitraxv is a single-file Java application with a Swing UI and no separate build system or database. It originated as a semester course project and remains centered on accessible IP-network concepts.

The application separates public-IP lookup from local-interface detection. Public lookup uses HTTPS, while local interfaces are read only from `NetworkInterface` and are never sent to ipwho.is.

### Problem statement

Understanding IP metadata can be confusing because public IP addresses, private/local addresses, carrier gateways, VPN addresses, routers, and geolocation estimates are often conflated.

The project provides a visible, controlled workflow so users can distinguish these concepts, inspect network-interface addresses, and avoid interpreting approximate metadata as precise tracking.

### Proposed solution

The desktop client provides a CardLayout-based interface with dedicated screens for onboarding and the major functions.

The core workflow is:

1. Enter or detect an address.
2. Validate it locally.
3. Request metadata from ipwho.is asynchronously.
4. Convert the provider response into a key/value report.
5. Optionally export PNG, CSV, or JSON, copy a summary, or revisit session history.

The live-map workflow starts a loopback-only HTTP server on a random port, opens the default browser to `127.0.0.1`, and requires the browser and user to explicitly share a point or GPS position.

### Target audience

| Audience | Requirement | Relevant functionality |
|---|---|---|
| Students | Demonstrate desktop GUI and network concepts | Swing screens, onboarding, IP validation |
| Instructors | Review scope and privacy assumptions | Documentation, dashboards, opt-in map |
| Technical users | Inspect public or local network metadata | Public lookup, interface detection, exports |
| Course evaluators | Verify a complete working prototype | Compilable Java source and executable entry point |

### Project scope

**Included in the current implementation**

- IPv4 and IPv6 address validation
- Public IP metadata lookup through ipwho.is
- Detection of active local, non-loopback IP addresses
- Opt-in Leaflet/OpenStreetMap location sharing
- Session-only history limited to 25 entries
- PNG, CSV, and JSON exports

**Partially implemented**

- Runtime screenshots or a documentation capture workflow
- Automated test suite and CI configuration

**Outside the current implementation**

- Tracking, monitoring, or locating another person's device
- Persistent account, database, or authentication storage
- Mobile application packaging

### Current implementation status

The implementation is complete enough to compile and operate as a semester demonstration. Core lookup and UI workflows are present. External success depends on internet access and availability of ipwho.is. Browser geolocation and Leaflet map access additionally depend on browser support and network access.

---

## 4. Why This Project Matters

### Practical problem

IP information is commonly mistaken for a precise user location or a unique device identifier. In many real networks, public IPs may belong to a router, carrier gateway, VPN endpoint, or shared infrastructure.

### Existing challenges

1. **Address ambiguity:** A public address and a private interface address describe different scopes.
2. **Approximate location:** Provider metadata commonly represents network location, not exact physical location.
3. **Privacy uncertainty:** Geolocation tools can request browser permission without clearly explaining where data is sent.
4. **Integration complexity:** Combining a Java GUI, HTTPS lookup, and browser communication requires clear boundaries.

### Project approach

GODFREY keeps all network-interface inspection local, sends only public-lookup requests to ipwho.is, binds the map bridge to loopback, validates incoming location values, and presents coordinates only after browser participation.

Swing UI work stays on the event thread while HTTP lookup work runs through `SwingWorker`, preventing network waits from blocking the interface.

### Expected benefits

| Area | Expected benefit | Implementation evidence |
|---|---|---|
| Education | Clarifies IP lookup concepts | Onboarding and plain-language privacy notes |
| Privacy | Prevents covert coordinate collection | Explicit browser permission and loopback bridge |
| Usability | Presents multiple IP values consistently | JTable metadata reports |
| Export | Supports offline review | PNG, CSV, JSON, and clipboard output |

### Limitations and practical considerations

Geolocation estimates are approximate and can be inaccurate. Public lookup availability depends on the third-party API. Session history is not persistent and is cleared when the app exits. The project is not an emergency, legal, or forensic tracking service.

---

## 5. Key Features

### Feature 01 â€” IPv4 and IPv6 Metadata Lookup

**Purpose:** Retrieve public network metadata for a supplied address.

**Description:** The app validates an input with a strict IPv4 pattern or `InetAddress`/`Inet6Address` detection, then requests provider metadata over HTTPS.

**How it works:**

1. Enter an address or press the public-IP lookup button.
2. Validate it locally.
3. Send a GET request to ipwho.is.
4. Parse the top-level JSON fields into a linked map.
5. Render supported fields in a result table.

**Technical implementation:** Java Swing, `HttpURLConnection`, `Inet6Address`, `Pattern`, and `SwingWorker`.

**User benefit:** Address metadata is accessible without manually parsing API JSON.

**Implementation status:** Implemented and verified by source review.

### Feature 02 â€” Local Network Interface Detection

**Purpose:** Identify active local IP addresses on this computer.

**Description:** Enumerates network interfaces and filters loopback, multicast, and unspecified addresses.

**How it works:**

1. Enumerate `NetworkInterface` instances.
2. Exclude inactive and loopback interfaces.
3. Classify each address as IPv4 or IPv6.
4. Group addresses by interface name.
5. Display results without an external API request.

**Technical implementation:** Java networking APIs and `Map` collections.

**User benefit:** The computer's own network scope can be inspected locally.

**Implementation status:** Implemented and verified by source review.

### Feature 03 â€” Opt-in Live Location Map

**Purpose:** Demonstrate browser geolocation and manual point selection.

**Description:** Starts a loopback HTTP server, serves Leaflet/OpenStreetMap HTML, and accepts a validated one-time location POST.

**How it works:**

1. Open the map in the default browser.
2. Select a map point or press â€œLocate me.â€
3. Grant or deny browser permission.
4. Send the selected data to the desktop loopback endpoint.
5. Display the coordinates in Swing.

**Technical implementation:** `com.sun.net.httpserver.HttpServer`, Leaflet 1.9.4, and OpenStreetMap tiles.

**User benefit:** Location sharing is explicit and isolated to the local machine.

**Implementation status:** Implemented; browser permission and geolocation behavior depend on the host environment.

### Feature inventory

| Feature | Status | Key implementation |
|---|---|---|
| Welcome and onboarding | Implemented | CardLayout, JLabel, JTextArea |
| Dashboard navigation | Implemented | Three module cards |
| IPv4/IPv6 lookup | Implemented | ipwho.is and SwingWorker |
| Device interface detection | Implemented | NetworkInterface and InetAddress |
| Session lookup history | Implemented | In-memory list capped at 25 entries |
| Live location map | Implemented | Loopback HttpServer and Leaflet |
| PNG/CSV/JSON export | Implemented | JFileChooser and Java I/O |
| Clipboard summary | Implemented | System clipboard |

### Supporting capabilities

- System Look and Feel fallback handling.
- Full-window resizing with bounded dimensions.
- Selectable, non-editable JTable reports.
- HTTP 8-second connect/read limits for metadata requests.
- Provider error handling and user-visible status messages.
- Loopback host, origin, content-type, token, coordinate, and body-size validation.

---

## 6. How It Works

### System execution overview

The application starts in `main`, applies the system look and feel when available, and constructs `MobileTrackingSystem` on the Swing event-dispatch thread.

### Primary execution lifecycle

1. A welcome screen introduces the application.
2. Onboarding explains IP identity and lookup workflow.
3. The dashboard routes users to lookup, map, or history.
4. Network work runs asynchronously.
5. Results update Swing components through `SwingWorker.done()`.
6. The window listener stops the loopback server when the frame closes.

### Request processing

Public metadata lookup issues a GET request to `https://ipwho.is/<address>`. An empty address asks the provider to infer the public egress address.

The JSON parser handles top-level JSON values but is intentionally custom. It does not use a third-party JSON library.

### Component interaction

The same application instance owns the cards, result model, history list, and loopback server. CardLayout replaces the displayed screen without opening a separate window.

### Data lifecycle

- IP metadata remains in `currentIpResult`.
- Lookup records remain in `lookupHistory`.
- History is reversed for newest-first display.
- Local export data is written only after a file chooser approval.
- Closing the application discards in-memory history.

### Failure handling

The app rejects invalid address strings, reports HTTP/provider failures, re-enables controls after worker completion, and shows dialogs for export and map failures.

---

## 7. Technology Stack

### Technology overview

| Area | Technology |
|---|---|
| Language | Java |
| Desktop UI | Java Swing/AWT |
| Public IP provider | ipwho.is |
| Browser map | Leaflet 1.9.4 |
| Map tiles | OpenStreetMap |
| Local server | JDK `com.sun.net.httpserver.HttpServer` |
| Export | PNG, CSV, JSON, clipboard |

### Programming languages

- Java for application logic and Swing UI.
- HTML, CSS, and JavaScript embedded as the browser map page.

### Frontend technologies

- Swing CardLayout and JTable.
- Custom dark gold/silver rendering.
- FileChooser dialogs and system clipboard integration.

### Backend technologies

There is no separate server-side application. The JDK HTTP server exists only to connect the desktop app with a browser for explicit location sharing.

### Database and storage

No database is used. The only persistent writes are user-selected PNG, CSV, or JSON export files. Lookup history is memory-only.

### External integrations

- ipwho.is for public IP metadata.
- Leaflet CDN for browser assets.
- OpenStreetMap tile service for map tiles.
- Default system browser for location interaction.

### Development and build tools

- JDK `javac`.
- Java runtime.
- Git/GitHub.
- No Maven or Gradle configuration is included.

---

## 8. Application Preview

### Interface overview

The interface uses a full-window Swing presentation with a welcome screen, onboarding cards, dashboard modules, result tables, and a session history table.

### Welcome and onboarding

The welcome screen presents the project identity and begins a four-step guide explaining IP addresses, acquisition methods, input, and result display.

### IP lookup and results

The IP input card provides manual lookup, public egress lookup, local interface detection, and status feedback. Results appear in a two-column JTable.

### Responsive behavior

The window uses a system-derived maximum size and a minimum size. Swing layouts adapt to available width and height, but this is a desktop interface rather than a responsive web UI.

### Non-visual project preview

Existing repository assets include a prior report and presentation. The new SVG documentation assets describe the project banner and architecture without claiming to be runtime screenshots.

---

## 9. Getting Started

### Prerequisites

- A JDK that includes the `jdk.httpserver` module.
- Java runtime support for Swing and AWT.
- Internet access for ipwho.is and map tile or Leaflet resources.
- A supported desktop browser for live-map access.

### Clone the repository

```bash
git clone https://github.com/TheOrionGD/Mobitraxv.git
cd Mobitraxv
```

### Install dependencies

No package installation is required for the Java source. External browser resources are loaded at runtime from Leaflet and OpenStreetMap.

### Environment configuration

No environment variables or API key are required. The `.env.example` file states that no environment variables were detected.

### Database setup

No database setup is required.

### Start the development environment

Compile and run from the repository root:

```bash
javac -d src/bin src/MobileTrackingSystem.java
java -cp src/bin MobileTrackingSystem
```

### Build the application

```bash
javac -d build src/MobileTrackingSystem.java
```

### Run tests

No automated test suite is currently included.

### Verify installation

The application is verified by a successful compilation. In a graphical environment, the welcome window should open and remain visible.

### Troubleshooting

| Problem | Likely cause | Resolution |
|---|---|---|
| `javac` is unavailable | JDK not installed or PATH missing | Install a JDK and verify `javac -version` |
| IP lookup fails | Offline or ipwho.is unavailable | Check internet access and API status |
| Map does not open | Browser integration unavailable | Verify a default browser and Desktop browsing support |
| Geolocation denied | Browser permission declined | Allow location in browser settings and retry |
| No local interface found | Virtual or network interfaces unavailable | Verify network adapters and interface status |

---

## 10. How to Use

### Initial access

Launch the app. Press **Get Started** on the welcome screen, then continue through four onboarding steps.

### Main application workflow

1. Open the dashboard.
2. Select IP Address Geolocation, Live Location Map, or Lookup History.
3. Follow that module's on-screen controls.

### IP lookup workflow

- Enter an IPv4 or IPv6 address and press **Retrieve Metadata**.
- Press **Fetch My Public IP** to ask ipwho.is for the egress address.
- Press **Detect This Device's IPs** to inspect local interfaces.
- Export or copy results from the metadata screen.

### Live location workflow

- Open the location map screen.
- Launch the browser map.
- Press **Locate me** to trigger browser permission or click the map manually.
- Press **Share selected point with desktop app** to send it to the local bridge.

### Lookup history

Select a record and press **Open Selected** to restore its report. **Clear History** removes in-memory records.

### Ending a session

Close the desktop window to stop the loopback server and discard session history.

---

## 11. Project Highlights

### Engineering highlights

- Clear separation of public lookup and local interface inspection.
- Graceful Swing rendering of asynchronous provider requests.
- Loopback-only browser communication with strict payload checks.
- Multiple export formats with a single metadata model.

### Important implementation decisions

- No tracking database or account system was introduced.
- A custom JSON parser avoids a third-party dependency.
- Session history is deliberately limited to 25 recent entries.
- Browser location sharing is opt-in and cannot start silently.

### Distinctive capabilities

The app combines network introspection, IP metadata, map interaction, and local exports in one small executable.

### Engineering challenges

Key challenges include safely mixing Swing updates with background HTTP work, handling IPv6 addresses, validating browser POST requests, and avoiding misleading claims about IP geolocation.

### Implementation status summary

Core desktop and location workflows are implemented. Automated tests, a formal build descriptor, and runtime screenshot assets are not included.

---

## 12. Technical Overview

### Project structure

```text
Mobitraxv/
â”œâ”€â”€ assets/
â”‚   â”œâ”€â”€ documentation/
â”‚   â”‚   â”œâ”€â”€ project-banner.svg
â”‚   â”‚   â””â”€â”€ architecture.svg
â”‚   â”œâ”€â”€ 2303811710421047.ppt
â”‚   â””â”€â”€ Old_Report.pdf
â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ MobileTrackingSystem.java
â”‚   â””â”€â”€ bin/
â”œâ”€â”€ .env.example
â”œâ”€â”€ .gitignore
â””â”€â”€ LICENSE
```

### Module responsibilities

All application responsibilities are implemented in `src/MobileTrackingSystem.java`. UI construction methods build individual cards, while lookup, export, history, and map methods provide behavior.

### Internal architecture

The class extends `JFrame` and owns a `CardLayout`. Utility methods read network state, call external APIs, parse provider values, validate map payloads, and export reports.

### Data flow

```text
User Input
  -> IPv4/IPv6 validation
  -> SwingWorker
  -> ipwho.is HTTPS request
  -> JSON parsing
  -> LinkedHashMap
  -> JTable / history / exports
```

### API interaction

The public API URL is `https://ipwho.is/`. Connect and read timeouts are eight seconds. HTTP status and provider `success` values are checked.

### Database interaction

No database interaction exists.

### State and processing

The app keeps metadata, history, location status, table models, and HTTP-server state as instance fields.

### Configuration management

The application has no external configuration file or secret key. The provider URL and UI constants are compiled into the source.

### Important implementation constraints

- Java source is single-file.
- Lookup history is not persistent.
- Geolocation requires a browser and operating-system permission.
- Map tile delivery and provider access require network connectivity.

---

## 13. Security and Reliability

### Authentication

No user authentication is implemented. The app is intended for local desktop use.

### Authorization

No application roles or authorization levels exist.

### Input validation

- IPv4 addresses use a strict pattern.
- IPv6 addresses must resolve through `InetAddress` as `Inet6Address`.
- Map latitude, longitude, accuracy, Host, Origin, Content-Type, JSON token, and body size are validated.

### Secret management

No secrets or API keys are used or stored.

### Data protection

Public-IP metadata is sent to ipwho.is. Local interface values remain local. Coordinates are sent only to the loopback HTTP server after a browser-side action.

### Error handling

The app reports invalid input, HTTP failures, provider failures, worker exceptions, export failures, and browser/map errors through labels or dialogs.

### Dependency security

The browser Leaflet and CSS resources use pinned CDN URLs and Subresource Integrity attributes for the JavaScript and stylesheet. Map tiles remain a third-party network request.

### Reliability considerations

Network lookup timeout values prevent indefinitely blocked provider calls. The loopback server has a finite 4096-character request limit.

### Known limitations

- No persistent history or database.
- No automated tests.
- No exact phone tracking.
- Geolocation accuracy and availability vary.
- Provider response structure may change independently of the app.

---

## 14. Testing and Deployment

### Testing strategy

The project currently has a compile/build verification strategy and source-level feature checks. A comprehensive automated strategy should include address validation, JSON parsing, export, loopback security, and UI smoke tests.

### Test inventory

No test classes or test framework dependencies are currently included.

### Execute tests

No repository test command is configured. Compilation is currently the available verification command:

```bash
javac -d src/bin src/MobileTrackingSystem.java
```

### Build verification

At the time of documentation, `javac -d src/bin src/MobileTrackingSystem.java` completed successfully in the repository environment.

### CI/CD

No GitHub Actions workflow or CI configuration was found.

### Deployment architecture

Deployment is local: compile the Java source, distribute the source or generated class files, and run the entry point on a desktop JDK.

### Deployment procedure

```bash
javac -d build src/MobileTrackingSystem.java
java -cp build MobileTrackingSystem
```

### Operational verification

After launch, verify the welcome screen, complete onboarding, perform a public lookup, detect local addresses, and open the browser map.

### Deployment limitations

No executable JAR packaging, installer, JPackage configuration, or cross-platform bundle is included.

---

## 15. Future Improvements

### Planned technical improvements

- Add a Maven or Gradle build.
- Generate a runnable shaded or normal JAR.
- Replace the custom parser with a maintained JSON library.
- Add persistent history as an optional local store.

### Architecture improvements

- Separate UI, network, parsing, and export concerns into packages.
- Move external API configuration to a properties file.
- Add dependency injection for testability.

### Feature improvements

- Search and filter history.
- Add configurable export themes.
- Display provider timestamps and lookup status.
- Improve accessibility with keyboard and assistive-navigation support.

### Testing improvements

- Add JUnit tests for address and JSON parsing.
- Mock ipwho.is responses.
- Test export file contents.
- Add loopback server security and location-validation tests.
- Add a headless compile/packaging CI workflow.

### Security improvements

- Validate provider SSL and response size more explicitly.
- Add configurable network timeouts.
- Document third-party privacy behavior.
- Reconsider browser resource loading for stronger offline support.

### Lessons Learned

The project demonstrates that a network lookup tool must distinguish technical capability from tracking claims. It also shows how Java Swing, SwingWorker, HTTP, browser resources, and loopback communication can work together in a self-contained desktop project.

---

## 16. Skills Demonstrated

### Technical skills

- Java and object-oriented application design.
- Swing/AWT interface implementation.
- HTTP networking and JSON parsing.
- IPv4/IPv6 and local-network API handling.
- JDK HTTP server development.
- Browser HTML, JavaScript, and Leaflet integration.

### Engineering skills

- User workflow design.
- Separation of synchronous UI and asynchronous network work.
- Input validation and controlled error reporting.
- Privacy-oriented feature boundaries.
- Export and in-memory state management.

### Problem-solving

The source resolves address validation, provider response normalization, browser-to-desktop communication, coordinate verification, and session-state presentation.

### Practical development experience

The project demonstrates compilation, desktop packaging considerations, third-party API integration, local HTTP bridging, and documentation-driven semester delivery.

---

## 17. Author Profile

### Project author

**TheOrionGD**

### Profiles

| Platform | Link |
|---|---|
| GitHub | https://github.com/TheOrionGD |
| Repository | https://github.com/TheOrionGD/Mobitraxv |

### Project contribution

This repository represents the authorâ€™s Java desktop implementation of IP metadata lookup and opt-in map-based location sharing for semester coursework.

### Repository contributors

The current repository metadata does not identify additional documented maintainers.

---

## 18. License and Acknowledgements

### License

This project is licensed under the [MIT License](LICENSE).

### Third-party acknowledgements

- [ipwho.is](https://ipwho.is/) for public IP metadata.
- [OpenStreetMap](https://www.openstreetmap.org/) for map tiles and mapping data.
- [Leaflet](https://leafletjs.com/) for browser mapping behavior.
- Java Swing/AWT and the JDK HTTP server for desktop and loopback functionality.

### Assets and references

- Project banner: `assets/documentation/project-banner.svg`
- Architecture diagram: `assets/documentation/architecture.svg`
- Original presentation: `assets/2303811710421047.ppt`
- Previous report: `assets/Old_Report.pdf`
- Product and design: [PRD](PRD.md), [Design](DESIGN.md), [User Flow](USER_FLOW.md)
- Engineering: [Architecture](ARCHITECTURE.md), [Tech Stack](TECH_STACK.md), [Database Schema](DATABASE_SCHEMA.md), [API Documentation](API_DOCUMENTATION.md)
- Delivery: [Task Tracking](TASK.md), [Acceptance Criteria](ACCEPTANCE_CRITERIA.md), [Contributing](CONTRIBUTING.md)
- Governance: [Changelog](CHANGELOG.md), [Code of Conduct](CODE_OF_CONDUCT.md), [Security](SECURITY.md)

### Final note

This project demonstrates IP metadata and explicit, opt-in geolocation in a desktop application. It should not be described or used as covert mobile-device tracking.

---

## Academic Course Context

This project was built for the following academic course/milestone:

| Field | Details |
|---|---|
| **Semester** | SEM-3 |
| **Course Code** | `CGB1201` |
| **Course Name** | Java Programming |
| **Credits** | 4 |
| **Result / Status** | B+ (Pass) |

---

## 19. Academic Course Mapping

This project was developed as part of the academic coursework undertaken during the Bachelor of Engineering in Computer Science and Engineering.

| Academic Detail | Information |
|---|---|
| Semester | SEM-3 |
| Course Code | CGB1201 |
| Course Name | Java Programming |
| Project Directory | Mobitraxv |

### Academic Context

Mobitraxv demonstrates core **Java Programming (`CGB1201`)** principlesâ€”including object-oriented GUI construction with Java Swing, asynchronous network I/O, local interface enumeration via `java.net.NetworkInterface`, and an embedded loopback HTTP serverâ€”within a self-contained desktop application.

### Concepts Applied

- Java Swing GUI Architecture (`CardLayout` navigation, custom dark-themed panels, and event handling)
- Java Networking APIs (asynchronous HTTPS requests to `ipwho.is` and `NetworkInterface` enumeration)
- Embedded HTTP Loopback Server (serving an opt-in Leaflet/OpenStreetMap geolocation page on `127.0.0.1`)
