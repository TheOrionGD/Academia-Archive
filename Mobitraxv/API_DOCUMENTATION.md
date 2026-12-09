# API Documentation

## 1. API Overview

The application integrates with one external API and exposes one local loopback HTTP bridge.

| Interface | Base URL | Purpose |
|---|---|---|
| ipwho.is | `https://ipwho.is/` | Public IP metadata lookup |
| Local map bridge | `http://127.0.0.1:<random-port>` | Browser map and location handoff |

No public application REST API or API version is defined.

## 2. External IP Metadata API

### `GET https://ipwho.is/{ip}`

- **Authentication:** None in source.
- **Headers:** No custom request header.
- **Path parameter:** Optional IP address. The application sends an empty path segment for public egress lookup.
- **Timeout:** 8-second connect timeout and 8-second read timeout.
- **Response:** Provider JSON.

The source checks HTTP status 200 and the top-level `success` field.

### Example provider fields consumed

| Provider field | Normalized field |
|---|---|
| `ip` | `query`, `ip` |
| `region` | `regionName` |
| `postal` | `zip` |
| `latitude` | `lat` |
| `longitude` | `lon` |
| `asn` | `as` |
| `id` | `timezone` |

Other top-level values such as `country`, `city`, `isp`, `org`, `mobile`, `proxy`, `hosting`, `continent`, and `type` are retained directly.

### Example success response structure

```json
{
  "success": true,
  "ip": "203.0.113.10",
  "type": "IPv4",
  "continent": "Example",
  "country": "Example Country",
  "region": "Example Region",
  "city": "Example City",
  "postal": "00000",
  "latitude": 12.345678,
  "longitude": 45.678901,
  "timezone": {
    "id": "Example/Region"
  },
  "asn": {
    "asn": 64500,
    "org": "Example Organization"
  }
}
```

The sample is illustrative and may not match ipwho.is nested response details.

### Example error format

The source reads the provider's top-level `message` and creates a Java exception:

```text
Failed: <provider message>
```

No formal provider SDK or versioned contract is declared.

## 3. Local Loopback API

### `GET /map`

- Binds to `127.0.0.1:<random-port>`.
- Requires exact loopback `Host` header matching the server address.
- Returns embedded HTML for Leaflet/OpenStreetMap.
- Sets `Cache-Control: no-store`.
- Sets a nonce-based Content-Security-Policy.

### `POST /location`

**Headers**

```text
Content-Type: application/json
Origin: http://127.0.0.1:<random-port>
Host: 127.0.0.1:<random-port>
```

**Body**

```json
{
  "token": "generated-uuid",
  "lat": 12.345678,
  "lon": 45.678901,
  "accuracy": 25
}
```

`accuracy` is optional; `lat` and `lon` are required.

**Validation**

- Exact loopback Host.
- Exact loopback Origin.
- JSON Content-Type.
- UUID token equal to `locationBridgeToken`.
- Body no larger than 4096 characters.
- Latitude between -90 and 90.
- Longitude between -180 and 180.
- Accuracy, if supplied, finite and non-negative.

**Success**

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"ok":true}
```

**Response status codes**

| Status | Meaning |
|---|---|
| 404 | Wrong method or Host |
| 403 | Wrong Content-Type or Origin |
| 413 | Request body exceeds 4096 characters |
| 400 | Invalid token or invalid coordinate values |
| 200 | Location accepted |

## 4. Authentication and Authorization

- ipwho.is: no API key implemented.
- Loopback `/location`: request token, origin, host, and content validation. This is not end-user authentication.
- No role or permission system.

## 5. Rate Limits

No application-level rate limit is implemented. No ipwho.is plan or rate limit is declared in the repository.

## 6. Webhooks

No webhooks are implemented.
