# Security Policy

## 1. Supported Versions

No formal release versions or support schedule are declared. The repository's current source in `src/MobileTrackingSystem.java` is the supported project state for review.

## 2. Security Architecture Overview

The application has two network surfaces:

1. Outbound HTTPS requests to ipwho.is.
2. A loopback-only JDK HTTP server for the browser map.

There is no remote backend, account system, database, or authentication system.

## 3. Implemented Security Controls

| Control | Verification |
|---|---|
| HTTP bridge binds to `127.0.0.1` | Implemented |
| Map bridge uses a random port | Implemented |
| `/location` requires POST | Implemented |
| Exact loopback Host check | Implemented |
| Exact loopback Origin check | Implemented |
| JSON Content-Type check | Implemented |
| Generated UUID token | Implemented |
| Coordinate range validation | Implemented |
| Accuracy validation | Implemented |
| 4096-character request body limit | Implemented |
| Cache-Control `no-store` | Implemented |
| Content-Security-Policy for `/map` | Implemented |
| Leaflet CSS/JS Subresource Integrity | Implemented |

## 4. Authentication and Authorization

No user authentication or role-based authorization exists. The location POST controls are technical request validation, not authenticated user authorization.

## 5. Secret Management

No API key or secret is read or stored. No environment variables are used. The location bridge UUID is generated at runtime and is not a secret credential.

## 6. Vulnerability Reporting

No verified security email or dedicated disclosure policy was found in the repository.

Use GitHub private Security Advisories or another private repository-owner contact mechanism if it is enabled. Do not post secrets, live tokens, private coordinates, or exploit details in a public issue.

Include:

- Affected file and method.
- Reproduction steps.
- Environment and JDK version.
- Impact.
- Suggested mitigation.

## 7. Responsible Disclosure Expectations

Report vulnerabilities privately, allow the repository owner reasonable time to assess and correct them, and avoid accessing data or systems unrelated to the reproduction.

Do not publish sensitive details before a fix or coordinated disclosure plan is available.

## 8. Security Response Process

No formal response timeline is declared. A maintainer should:

1. Confirm receipt privately.
2. Reproduce and assess severity.
3. Develop and test a fix.
4. Publish an appropriate resolution.
5. Document the change in [CHANGELOG.md](CHANGELOG.md) if meaningful.

## 9. Dependency and Configuration Considerations

- No Java dependencies are declared.
- Leaflet is loaded from a CDN at version 1.9.4.
- OpenStreetMap receives normal tile requests.
- ipwho.is receives public IP lookup requests.
- Browser geolocation is controlled by browser and operating-system permissions.
- A JDK version is not pinned.

## 10. Known Security Limitations

- ipwho.is availability and response behavior are external.
- Leaflet/OSM/UNPKG availability and integrity depend on external providers.
- No formal TLS verification customization or certificate pinning is configured.
- No automated security test suite.
- No persistent audit log.
- Location accuracy is user/browser controlled and can be approximate or misleading.
- Public IP lookup does not guarantee exact device or person identity.
