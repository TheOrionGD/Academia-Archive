# Technology Stack

## 1. Programming Language

| Technology | Version | Operational status | Purpose |
|---|---|---|---|
| Java | JDK version not declared | Compiles with available JDK | Desktop application and HTTP bridge |

No Java version, Maven version, Gradle wrapper, or build properties are declared in the repository.

## 2. Frontend and Desktop UI

| Technology | Purpose | Status |
|---|---|---|
| Java Swing | Desktop UI | Implemented |
| Java AWT | Windowing, graphics, clipboard, browser launch | Implemented |
| CardLayout | Screen navigation | Implemented |
| JTable/DefaultTableModel | Results and history | Implemented |
| JFileChooser | Export destination selection | Implemented |
| BufferedImage/ImageIO | PNG export | Implemented |

No frontend framework or package manager is used.

## 3. Backend Runtime

| Technology | Purpose | Status |
|---|---|---|
| JDK `com.sun.net.httpserver.HttpServer` | Loopback browser-to-desktop endpoint | Implemented |
| Executors | Daemon HTTP handler threads | Implemented |
| `SwingWorker` | Asynchronous provider lookup | Implemented |

There is no separate application server or deployed backend.

## 4. Database

No database technology is configured or used.

## 5. Authentication

No authentication technology is configured. The HTTP bridge uses a generated UUID token, loopback Host validation, and Origin/content-type checks for location POST requests; it is not a user authentication system.

## 6. AI/ML

No AI or machine learning libraries or services are used.

## 7. External APIs and Integrations

| Integration | Version/configuration | Status |
|---|---|---|
| ipwho.is | HTTPS at `https://ipwho.is/` | Implemented in source; current service availability not verified |
| Leaflet | 1.9.4 CDN | Implemented in source; runtime CDN availability not verified |
| OpenStreetMap | `https://tile.openstreetmap.org/{z}/{x}/{y}.png` | Implemented; runtime tile service availability not verified |
| Default system browser | `Desktop.Action.BROWSE` | Implemented; host/browser support unverified |

## 8. Build Tools

The repository has no Maven or Gradle descriptor. The only verified build command is:

```bash
javac -d src/bin src/MobileTrackingSystem.java
```

There is no package manager dependency manifest.

## 9. Infrastructure and Deployment

- No container configuration.
- No CI/CD workflow.
- No cloud deployment configuration.
- No installer or JAR packaging configuration.
- Deployment is local Java compilation and execution.

Run commands:

```bash
javac -d build src/MobileTrackingSystem.java
java -cp build MobileTrackingSystem
```

The run command is a direct verification of the Java entry point, not evidence of a packaged deployment artifact.

## 10. Dependency Versions

The JDK APIs are not pinned to a specific JDK version. Leaflet is pinned to 1.9.4 in the browser HTML. No third-party Java dependencies are declared.

## 11. Configured Versus Operationally Verified

Configured and source-verified:
- ipwho.is URL
- Leaflet resources
- OpenStreetMap tile URL
- `com.sun.net.httpserver` bridge

Operationally verified:
- Java compilation succeeded in the available environment.

Not operationally verified:
- Live provider responses
- Browser location permission
- Leaflet/OSM runtime loading
- Cross-platform behavior
