# Database Schema

## 1. Database Technology

No database technology is configured or used. The repository contains no SQL files, migrations, ORM dependencies, database drivers, or database configuration.

The project is therefore considered an in-memory desktop application for data state.

## 2. Persisted Collections and Tables

None.

## 3. Verified In-Memory Entities

### Lookup History Entry

| Field | Java type | Required/optional | Source |
|---|---|---|---|
| `query` | `String` | Optional | ipwho.is `ip` or public lookup result |
| `country` | `String` | Optional | ipwho.is response |
| `city` | `String` | Optional | ipwho.is response |
| `isp` | `String` | Optional | ipwho.is response |
| `lat` | `String` | Optional | ipwho.is normalized `latitude` |
| `lon` | `String` | Optional | ipwho.is normalized `longitude` |

Additional provider fields are retained in `LinkedHashMap<String, String>`.

### Current IP Result

The `currentIpResult` map contains provider fields or local-interface labels and values. There is no fixed row schema for all provider responses.

| Storage | Verified behavior |
|---|---|
| `lookupHistory` | `ArrayList<Map<String, String>>`, newest 25 entries |
| `currentIpResult` | `LinkedHashMap<String, String>` for the active report |
| `historyTable` | Derived display only |
| `ipResultTable` | Derived display only |

## 4. Keys and Relationships

- No primary keys or foreign keys.
- Provider keys are used only as map keys.
- History entries are ordered by insertion and limited in size.
- There is no relationship between a history entry and a persistent database record.

## 5. Validation Rules

- IP input is validated before a lookup.
- Provider `success` must equal `true` (case-insensitive) before results are accepted.
- History is not persisted.
- Location coordinates are validated separately, but are not stored in the database or history.

## 6. Data Lifecycle

- Metadata enters `currentIpResult`.
- Public lookup adds a copy to `lookupHistory`.
- Local interface lookup does not add a history entry.
- History retains at most 25 entries.
- Clearing history removes all in-memory entries.
- Closing the application discards history and current metadata.

## 7. Migrations and Seed Data

No migrations or seed data exist.

## 8. Example Safe Records

These are examples of display data, not real lookups:

```text
query=203.0.113.10
country=Example Country
city=Example City
isp=Example ISP
lat=12.345678
lon=45.678901
```

The IP address uses reserved documentation space. The coordinate and organization values are illustrative.

## 9. Data Integrity Considerations

- Provider values are not guaranteed to be accurate or complete.
- No strict schema or migration enforcement exists.
- Exported data contains only the in-memory current result.
- No confidential secret fields are configured.
