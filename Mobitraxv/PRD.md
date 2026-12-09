# Product Requirements Document

## 1. Product Overview and Vision

GODFREY — Mobile Tracking System is a Java Swing desktop application for educational IP metadata lookup and explicit browser geolocation demonstration. It is implemented as `src/MobileTrackingSystem.java`.

The product vision is to show the difference between public IP metadata, local interface addresses, and user-approved location sharing without claiming to covertly track a person or device.

Related documents: [Design](DESIGN.md), [Architecture](ARCHITECTURE.md), [User Flow](USER_FLOW.md), [Acceptance Criteria](ACCEPTANCE_CRITERIA.md).

## 2. Problem Statement

Public and private IP concepts are easy to misunderstand. IP lookup results are approximate, public addresses can represent shared network infrastructure, and browser geolocation requires explicit consent. The application provides a controlled educational interface that makes these boundaries visible.

## 3. Objectives

1. Validate IPv4 and IPv6 addresses.
2. Retrieve public network metadata through ipwho.is.
3. Detect active local, non-loopback network-interface addresses.
4. Allow an explicitly shared browser location or selected map point.
5. Export and copy lookup results.

## 4. Target Users and Personas

| Persona | Need | Provided capability |
|---|---|---|
| Student | Learn desktop networking concepts | Onboarding, IP lookup, local interface detection |
| Instructor | Review application scope and privacy behavior | Dashboard and clear limitations |
| Technical user | Inspect network metadata | Metadata tables and exports |
| Course evaluator | Verify a semester implementation | Compilable Java application |

## 5. Functional Requirements

| ID | Requirement | Status |
|---|---|---|
| FR-01 | Welcome screen and four-step onboarding | Implemented |
| FR-02 | Dashboard navigation | Implemented |
| FR-03 | Validate IPv4 and IPv6 input | Implemented |
| FR-04 | Retrieve ipwho.is metadata | Implemented, external service operational status unverified |
| FR-05 | Retrieve public egress IP metadata | Implemented, external service operational status unverified |
| FR-06 | Detect active local non-loopback interfaces | Implemented |
| FR-07 | Display IP metadata in a table | Implemented |
| FR-08 | Preserve 25 newest lookup entries in memory | Implemented |
| FR-09 | Export PNG, CSV, and JSON | Implemented |
| FR-10 | Copy a lookup summary | Implemented |
| FR-11 | Open Leaflet/OpenStreetMap in a browser | Implemented, browser/network behavior unverified |
| FR-12 | Share browser location only after explicit action | Implemented |
| FR-13 | Validate loopback location payload | Implemented |

## 6. Non-Functional Requirements

- **Platform:** Desktop Java supported by Swing and AWT.
- **Usability:** Gold/silver identity, clear labels, status feedback, and dialog errors.
- **Privacy:** No covert location collection; local address detection stays local.
- **Reliability:** 8-second provider connect/read timeouts and 4096-byte location-body limit.
- **Portability:** Uses standard JDK APIs plus JDK HTTP server support.
- **Availability:** External API and map features require internet access.
- **Persistence:** No database or persistent lookup history.

## 7. User Stories and Use Cases

- As a student, I can enter an IP to understand its provider metadata.
- As a technical user, I can detect local interface addresses without sending them to the provider.
- As a map user, I can grant browser permission and send one location to the desktop app.
- As a report user, I can save or copy metadata.
- As a privacy-conscious user, I can inspect the app's explicit geolocation boundary.

## 8. Product Scope

**In scope:** lookup, local interface detection, opt-in map, history, and exports.

**Out of scope:** tracking unknown devices or people, account management, authentication, persistent storage, mobile packaging, emergency tracking, and forensic identification.

**Partially implemented:** documentation visual assets and test automation.

**Planned but not implemented:** Maven/Gradle build, JAR packaging, persistent history, and automated tests.

## 9. Dependencies and Constraints

- JDK includes `com.sun.net.httpserver`.
- ipwho.is must be reachable.
- A supported browser and browser geolocation permission are required for device location.
- Leaflet and map tiles require internet access.
- OpenStreetMap and Leaflet behavior may change outside repository control.

## 10. Success Criteria

The implementation is successful when the application compiles, the welcome and dashboard screens display, valid addresses return a report or a clear provider error, local interfaces are listed, exports are written only with user approval, and location data is accepted only through validated loopback requests.

---

See [TASK.md](TASK.md) for remaining work and [SECURITY.md](SECURITY.md) for security boundaries.
