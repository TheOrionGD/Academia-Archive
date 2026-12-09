# System Architecture

## 1. Overview

Timatendx is a three-tier Java web application:

1. Browser presentation using HTML, CSS, and AngularJS.
2. Servlet application layer using Java `HttpServlet` classes.
3. MySQL persistence using JDBC and DAO classes.

Related: [README](README.md), [Database](DATABASE_SCHEMA.md), [API](API_DOCUMENTATION.md), [User flows](USER_FLOW.md).

## 2. Architecture style

The application uses direct servlet routing and a thin DAO layer. It is not a microservice system and does not use a Spring application server or ORM.

```mermaid
flowchart LR
    Browser["Browser: HTML, CSS, AngularJS"]
    Servlet["Java Servlets"]
    DAO["StudentDAO / AttendanceDAO"]
    JDBC["DBUtil JDBC"]
    MySQL[("MySQL attendance_db")]

    Browser -->|"HTTP JSON"| Servlet
    Servlet --> DAO
    DAO --> JDBC
    JDBC --> MySQL

    classDef core fill:#414A4C,stroke:#D4AF77,stroke-width:2px,color:#F8F6F0
    classDef silver fill:#C0C0C0,stroke:#C9A227,stroke-width:2px,color:#1A1A1D
    class Browser,Servlet,DAO,JDBC core
    class MySQL silver
```

## 3. Frontend architecture

- [index.html](src/main/webapp/index.html) defines the page and loads AngularJS 1.8.2.
- [app.js](src/main/webapp/js/app.js) owns view state, dates, student/record arrays, alerts, and HTTP calls.
- [styles.css](src/main/webapp/css/styles.css) implements the charcoal/silver/gold theme.
- [landing.html](src/main/webapp/landing.html) is an additional static page but is not registered by the application controller or servlet mappings.

No frontend build system or route module is present.

## 4. Backend modules

| Module | Responsibility |
|---|---|
| `ApiRootServlet` | Returns advertised endpoint names and 404 for unknown `/api/*` paths |
| `StudentServlet` | GET student list and POST new student |
| `AttendanceServlet` | GET endpoint description and POST attendance batch |
| `ViewAttendanceServlet` | GET all or date-filtered attendance |
| `StudentDAO` | Student SELECT and INSERT |
| `AttendanceDAO` | Attendance delete/batch insert and joined SELECT |
| `DBUtil` | Load MySQL JDBC driver and open connections |
| Model classes | Hold serialized student and attendance fields |

## 5. Request lifecycle

```mermaid
sequenceDiagram
    participant Browser
    participant Servlet
    participant DAO
    participant DB

    Browser->>Servlet: GET or POST JSON/query
    Servlet->>Servlet: Validate required fields
    Servlet->>DAO: Call DAO method
    DAO->>DB: Prepared JDBC SQL
    DB-->>DAO: Rows or SQL result
    DAO-->>Servlet: Model list or SQLException
    Servlet-->>Browser: Gson JSON and HTTP status
```

## 6. Data flow

**Roster:** AngularJS → `StudentServlet` → `StudentDAO` → MySQL → Gson → AngularJS.

**Attendance submission:** AngularJS JSON → `AttendanceServlet` → `AttendanceRecord` objects → `AttendanceDAO` → delete and batch insert → commit.

**History:** AngularJS query parameter → `ViewAttendanceServlet` → `AttendanceDAO` joined query → Gson JSON → HTML table.

## 7. Transaction behavior

`AttendanceDAO.saveAttendance()`:

1. Opens a JDBC connection.
2. Disables auto-commit.
3. Deletes attendance rows for the supplied date.
4. Adds rows to a JDBC batch.
5. Executes the batch.
6. Commits.

No explicit rollback or savepoint is present.

## 8. Configuration

- Maven build and packaging: [pom.xml](pom.xml).
- Servlet mappings: [web.xml](src/main/webapp/WEB-INF/web.xml).
- Database settings: [DBUtil.java](src/main/java/com/ams/util/DBUtil.java).
- Environment file: [.env.example](.env.example) contains no live variables.

## 9. Deployment architecture

The intended deployment is a WAR under Apache Tomcat and a separate local MySQL instance.

```mermaid
flowchart LR
    Client["Browser"]
    Tomcat["Apache Tomcat"]
    WAR["Attendance Management WAR"]
    MySQL[("MySQL 3306")]

    Client -->|"HTTP"| Tomcat
    Tomcat --> WAR
    WAR -->|"JDBC"| MySQL

    classDef core fill:#414A4C,stroke:#D4AF77,stroke-width:2px,color:#F8F6F0
    class Client,Tomcat,WAR core
    class MySQL fill:#C0C0C0,stroke:#C9A227,stroke-width:2px,color:#1A1A1D
```

The repository provides [run_system.ps1](run_system.ps1), but it assumes specific `D:\XAMPP` paths and manual MySQL startup.

## 10. Known limitations

- No authentication or authorization layer.
- No service discovery or external API gateway.
- No environment-based database configuration.
- Frontend context path is hard-coded.
- `/api/*` advertises routes that do not match servlet mappings.
- No health checks, retries, observability, or container deployment.
- No automated architectural or integration tests.
