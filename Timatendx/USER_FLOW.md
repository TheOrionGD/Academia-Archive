# User and System Workflows

## 1. Roles

| Role | Implemented permissions | Restrictions |
|---|---|---|
| Any application user | Load, mark, submit, and view attendance | No authentication or access control |
| Database administrator | Initialize or maintain MySQL | Outside the browser application |

## 2. Registration and login

Not implemented. No registration, login, logout, password recovery, or session code exists.

## 3. Main navigation

```mermaid
flowchart TD
    A["Open application"] --> B["AngularJS initializes"]
    B --> C["Load students"]
    B --> D["Load attendance"]
    C --> E{"Choose view"}
    D --> E
    E -->|Mark Attendance| F["Select date and statuses"]
    E -->|View Records| G["Filter or review records"]

    classDef core fill:#414A4C,stroke:#D4AF77,stroke-width:2px,color:#F8F6F0
    class A,B,C,D,E,F,G core
```

## 4. Mark attendance

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser
    participant StudentServlet
    participant AttendanceServlet
    participant AttendanceDAO
    participant MySQL

    Browser->>StudentServlet: GET /students
    StudentServlet->>MySQL: SELECT students
    MySQL-->>StudentServlet: Student rows
    StudentServlet-->>Browser: JSON students
    User->>Browser: Select date and statuses
    Browser->>AttendanceServlet: POST /attendance
    AttendanceServlet->>AttendanceDAO: saveAttendance(date, records)
    AttendanceDAO->>MySQL: DELETE date rows
    AttendanceDAO->>MySQL: BATCH INSERT records
    AttendanceDAO->>MySQL: COMMIT
    MySQL-->>Browser: Success through JSON response
```

## 5. Review attendance

1. Switch to View Records.
2. All attendance is loaded automatically.
3. Optionally select a date.
4. Select Filter.
5. GET `/view-attendance?date=YYYY-MM-DD`.
6. The joined result renders in the table.
7. No records produces an empty-state message.

## 6. Clear filter

1. Select Clear.
2. Clear the client date value.
3. GET `/view-attendance` without `date`.
4. Render all records.

## 7. Error paths

| Event | Behaviour |
|---|---|
| Student load fails | Unable-to-load-students alert |
| Missing date | Select-a-valid-date error |
| Malformed JSON | HTTP 400 |
| Attendance SQL failure | HTTP 500 |
| Attendance load fails | Unable-to-fetch-attendance alert |
| No records | Empty-state message |

## 8. Session handling

There is no application session. Closing the browser ends the UI interaction. Stopping Tomcat/MySQL ends the local service.

## 9. Unimplemented journeys

- Registration and login.
- Password recovery.
- Role-specific navigation.
- Student create/edit/delete in the UI.
- Attendance export.
- Audit review.

Related files: [Acceptance criteria](ACCEPTANCE_CRITERIA.md), [API](API_DOCUMENTATION.md), [Architecture](ARCHITECTURE.md).
