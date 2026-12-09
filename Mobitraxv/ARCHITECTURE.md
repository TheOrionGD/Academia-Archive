# System Architecture

## 1. Architecture Overview

Mobitraxv is a single-process Java desktop application. It uses Swing for presentation, Java networking for provider requests and local interfaces, JDK `HttpServer` for a loopback browser bridge, and an embedded browser page for Leaflet/OpenStreetMap.

Related: [Tech Stack](TECH_STACK.md), [API Documentation](API_DOCUMENTATION.md), [Database Schema](DATABASE_SCHEMA.md).

## 2. Architecture Style

The architecture is a monolithic Swing application with direct method calls and no separated backend service. It follows a screen-oriented UI architecture through `CardLayout`.

## 3. Frontend Architecture

`MobileTrackingSystem` extends `JFrame` and constructs:

- Welcome panel
- Onboarding panel
- Dashboard
- IP input/result panels
- Live map panel
- Lookup history panel

Swing UI updates are generally performed on the event-dispatch thread. Network requests use `SwingWorker`.

## 4. Backend Architecture

There is no standalone server. The JDK HTTP server is a local feature bridge that serves `/map` and accepts `/location` posts only on `127.0.0.1`.

## 5. Service and Module Responsibilities

| Component | Responsibility |
|---|---|
| `main()` | Apply look and feel and launch Swing |
| `build*Screen()` | Construct UI screens |
| `processIpInput()` | Validate and start lookup |
| `fetchIpMetadata()` | Call ipwho.is and parse JSON |
| `getDeviceIpAddresses()` | Enumerate network interfaces |
| `startLocationBridge()` | Bind loopback HTTP server |
| `handleLocationPost()` | Validate and forward location payload |
| `buildLeafletPage()` | Generate browser map |
| Export methods | Write image, CSV, and JSON |
| History methods | Maintain and display memory-only records |

## 6. Architecture Diagram

```mermaid
flowchart LR
  U[Desktop User] --> SW[Swing JFrame/CardLayout]
  SW --> IP[IP Input and Validation]
  IP --> WORK[SwingWorker]
  WORK --> WHO[ipwho.is HTTPS]
  SW --> NET[NetworkInterface Enumeration]
  SW --> EXP[PNG/CSV/JSON Export]
  SW --> MEM[25-entry Session History]
  SW --> BR[127.0.0.1 HTTP Bridge]
  BR --> MAP[Leaflet/OpenStreetMap Browser Page]
  MAP --> LOC[User-approved location POST]
  LOC --> BR
  BR --> SW
```

## 7. Communication Between Services

- Swing to ipwho.is: HTTPS GET.
- Swing to local browser: HTTP GET `/map`.
- Browser to Swing bridge: HTTP POST `/location`.
- Browser to Leaflet CDN: HTTPS script/CSS GET.
- Browser to OpenStreetMap: tile requests.
- Swing to user file system: export writes.

## 8. Request-Response Lifecycle

```mermaid
sequenceDiagram
  actor User
  participant UI as Swing UI
  participant Worker as SwingWorker
  participant API as ipwho.is

  User->>UI: Enter IP and retrieve
  UI->>UI: Validate IPv4/IPv6
  UI->>Worker: Start lookup
  Worker->>API: GET HTTPS
  API-->>Worker: JSON or HTTP error
  Worker-->>UI: Map or exception
  UI-->>User: Table, status, or error dialog
```

## 9. Location Lifecycle

```mermaid
sequenceDiagram
  actor User
  participant UI as Swing UI
  participant Bridge as Loopback HttpServer
  participant Browser

  UI->>Bridge: Start on 127.0.0.1 random port
  UI->>Browser: Open /map
  Browser-->>User: Browser location permission
  User->>Browser: Locate or select point
  Browser->>Bridge: POST /location with token
  Bridge->>Bridge: Validate host, origin, type, token, values
  Bridge-->>UI: invokeLater update
  UI-->>User: Coordinate status
```

## 10. Data Flow

Provider metadata is parsed into `LinkedHashMap<String, String>`, normalized with aliases, copied into session history, and converted into table rows. Exports read `currentIpResult`.

Local interface addresses are converted to a separate `LinkedHashMap` and are not added to lookup history.

## 11. Authentication and Authorization

No user authentication or authorization exists. The location POST uses technical request validation, not authentication of a human user.

## 12. Deployment Architecture

The current deployment is a local Java process. Classes are compiled into `src/bin` or another chosen build directory. No JAR, installer, container, or remote deployment descriptor exists.

## 13. Known Limitations

- Single source file creates high coupling.
- Custom JSON parsing is narrow.
- No persistence or separate service boundaries.
- External provider/CDN/tile availability is uncontrolled.
- Cross-platform browser support is not automated.
