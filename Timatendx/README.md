<table align="center" width="100%">
  <tr>
    <td align="center" style="border: 2px solid #C9A227; padding: 28px; background-color: #414A4C;">
      <h1 align="center"><strong>Timatendx Workforce</strong></h1>
      <p align="center">
        <em>A lightweight Java and MySQL attendance management system for marking and reviewing daily student records.</em>
      </p>
    </td>
  </tr>
</table>

---

<p align="center">
  <img src="src/main/webapp/favicon.png" alt="Timatendx Workforce â€” Application Icon" width="96" />
</p>

<p align="center">
  [![License](https://img.shields.io/badge/License-MIT-C9A227?style=flat-square)](LICENSE)
  [![Status](https://img.shields.io/badge/Status-Academic%20Semester%20Project-C0C0C0?style=flat-square)]()
  [![Technology](https://img.shields.io/badge/Built%20With-Java%2021-D4AF77?style=flat-square)]()
</p>

<p align="center">
  <strong>A servlet-based attendance dashboard with a responsive AngularJS interface and JDBC-backed MySQL storage.</strong>
</p>

---

## 1. Project Title and Tagline

### Timatendx Workforce

Timatendx Workforce is a full-stack attendance management application implemented as a Java web application. It lets an administrator view a student roster, assign a Present or Absent status to each student for a selected date, submit the complete batch, and retrieve or filter the resulting attendance history.

The repository focuses on a practical academic attendance workflow rather than enterprise identity, payroll, or workforce scheduling. It demonstrates traditional Java Servlet routing, JDBC persistence, JSON serialization, an AngularJS browser client, and responsive CSS within a Maven-packaged WAR.

**Tagline:** Mark attendance clearly. Review records consistently.

| Project information | Details |
|---|---|
| Project name | Timatendx Workforce |
| Project category | Academic web application |
| Primary domain | Student attendance management |
| Development status | Functional prototype with no automated test suite |
| Primary language | Java |
| Main framework | Java Servlet API 4.0.1 and AngularJS 1.8.2 |
| Repository | [https://github.com/TheOrionGD/Timatendx](https://github.com/TheOrionGD/Timatendx) |
| License | MIT |

### Project identity

What distinguishes Timatendx from a generic CRUD application is its date-scoped batch submission model. A submission deletes the existing attendance rows for the selected date and inserts the complete submitted roster in one JDBC transaction. This makes the latest submission authoritative for that date instead of creating duplicate records.

The primary objective is to provide a compact, understandable attendance system that combines server-side Java data access with a browser interface that can be deployed to Apache Tomcat. The intended environment is a local or laboratory setup, primarily for a course, classroom, or small institutional roster.

The repository represents a three-tier web application: a static HTML/AngularJS presentation layer, Java Servlet and DAO application logic, and a MySQL 8.0-compatible data layer.

### Project objectives

1. Provide a usable interface for recording daily student attendance.
2. Prevent duplicate student attendance rows for the same date through database constraints and replacement transactions.
3. Separate browser presentation, HTTP handling, DAO logic, models, and SQL persistence.
4. Provide a Maven-packaged web application that can be deployed to Apache Tomcat.

---

## 2. Visual Showcase

### Primary application preview

No repository-owned application screenshot or generated project banner is currently available. The only verified visual asset is the application favicon shown below.

![Application favicon](src/main/webapp/favicon.png)

*Figure 1: The verified favicon used by [index.html](src/main/webapp/index.html).*

### Additional visual references

| Preview | Description |
|---|---|
| ![Application favicon](src/main/webapp/favicon.png) | The PNG favicon declared in the main page head |
| No additional screenshot | No verified screenshots of the mark-attendance or record-history screens are stored in the repository |
| No architecture image | The architecture is represented with a verified Mermaid diagram in this README |

### Architecture preview

```mermaid
flowchart LR
    Browser["HTML + AngularJS + CSS"]
    Servlets["Java Servlets"]
    DAOs["JDBC DAOs"]
    MySQL[("MySQL attendance_db")]

    Browser -->|"GET /students"| Servlets
    Browser -->|"POST /attendance"| Servlets
    Browser -->|"GET /view-attendance"| Servlets
    Servlets --> DAOs
    DAOs --> MySQL
```

*Figure 2: The verified browser-to-servlet-to-DAO-to-Mysql request path.*

### Visual asset information

- Main interface: Dark charcoal surface with grey, silver, and gold styling.
- Navigation: Two AngularJS-backed buttons switch between Mark Attendance and View Records.
- Primary workflow: Select a date, change individual statuses, submit, and review the records table.
- Responsive behavior: CSS uses flexible grids and a `860px` media query for narrower layouts.
- Design characteristics: Rounded cards, KPI counters, highlighted present cards, alternate student action controls, and temporary alert feedback.

> No fictional screenshots or missing image paths are used in this section.

---

## 3. About the Project

### Project overview

Timatendx began as a team attendance and time-tracking course project and is now implemented as a Java/Maven web application. The repository contains the frontend, HTTP servlets, database access classes, SQL initialization script, deployment helper, and course documentation.

The project solves the need for a simple daily attendance record interface. It does not attempt to replace a full institutional information system and does not implement payroll, leave management, timetable management, or workforce analytics.

### Problem statement

Manual or ad hoc attendance capture can cause incomplete records, duplicate entries, inconsistent status values, and difficult historical review. The course implementation addresses these concerns with a date-scoped roster, a fixed Present/Absent status model, database uniqueness, and a date-filtered history table.

The implementation also provides a compact integration exercise for HTTP, JSON, JDBC, SQL transactions, Maven packaging, and servlet deployment.

### Proposed solution

The browser loads the student roster and existing attendance records. The user switches between the marking and history views, changes statuses, selects a date, and submits a JSON batch. The servlet validates basic payload structure, converts request items into domain objects, and delegates persistence to `AttendanceDAO`.

For a selected date, `AttendanceDAO` disables auto-commit, deletes prior rows, performs a batch insert, and commits. Date-filtered attendance is retrieved by joining `attendance` to `students` and is ordered by date descending and student name.

### Target audience

| Audience | Requirement | Relevant functionality |
|---|---|---|
| Faculty or laboratory administrators | Record attendance for a known class or session | Student cards, date selection, batch submit |
| Academic reviewers | Inspect implemented Java web concepts | Servlet, DAO, JDBC, Maven, SQL, and AngularJS code |
| Course students | Practice a semester-end application | Marking workflow and filtered history |
| Local system administrators | Deploy a small internal application | WAR packaging and MySQL initialization script |

### Project scope

**Included in the current implementation**

- Student roster retrieval and alphabetical sorting.
- Present/Absent status assignment for each loaded student.
- Date-based attendance batch replacement.
- Attendance history retrieval with optional date filtering.
- Dark, silver, and gold responsive browser interface.

**Partially implemented**

- Student creation through `POST /students`; there is no corresponding UI form.
- API root metadata under `/api/*`; the frontend does not use it.
- PowerShell deployment automation; it depends on hard-coded local XAMPP and Tomcat paths.

**Outside the current implementation**

- Authentication, authorization, and role management.
- Automated tests, CI/CD workflows, and container deployment.
- Student editing or deletion, attendance exports, and reporting dashboards.

### Current implementation status

The core marking and history workflow is implemented and structurally complete. It is a local-development prototype rather than a verified production system: database credentials are hard-coded, credentials and environment variables are not externalized, no automated tests exist, and the repository's PowerShell script assumes a specific Windows/XAMPP installation.

---

## 4. Why This Project Matters

### Practical problem

Daily attendance produces a small but repeated data-management workload. Incomplete batch submissions and duplicate date entries can make reports inaccurate even when the underlying concept is simple.

### Existing challenges

1. **Duplicate session records:** The system addresses this with a unique `(student_id, date)` constraint and date-scoped deletion before insertion.
2. **Mixed user-interface and persistence concerns:** The repository separates controllers, DAOs, models, views, and SQL setup.
3. **Local configuration variability:** Database and deployment settings are currently file- or machine-specific rather than environment-driven.

### Project approach

The application uses a small amount of infrastructure: Java EE 8-era `javax.servlet` APIs, direct JDBC, Gson JSON conversion, and a browser-only AngularJS client. Maven packages all server and web resources as a WAR.

The delete-and-batch-insert strategy keeps one submitted state per student per date. Direct SQL and small DAOs keep the academic implementation understandable; try-with-resources closes connections and statements.

### Expected benefits

| Area | Expected benefit | Implementation evidence |
|---|---|---|
| Attendance entry | One submission updates all loaded student statuses | `AttendanceServlet` and `AttendanceDAO.saveAttendance` |
| Data consistency | The database rejects duplicate student/date pairs | `UNIQUE (student_id, date)` in `init_db.sql` |
| History review | Records can be filtered by date or listed completely | `ViewAttendanceServlet` and `/view-attendance` |
| Deployment | The project has a single Maven WAR artifact | `packaging: war` in `pom.xml` |

### Limitations and practical considerations

The application has no authentication or authorization, and servlet endpoints can be called directly. Database credentials are not configurable through the supplied environment example, and the frontend uses context-path-specific absolute URLs. No health endpoint or production monitoring is provided.

---

## 5. Key Features

### Feature 01 â€” Student roster loading

**Purpose:** Present the configured student list for a marking session.

**Description:** The AngularJS controller requests the student endpoint when it initializes. Each returned student is assigned `Absent` by default.

**How it works:**

1. `index.html` initializes `attendanceApp`.
2. `MainController.loadStudents()` sends `GET /attendance-management-system-1.0.0/students`.
3. `StudentServlet` calls `StudentDAO.getAllStudents()`, returning JSON ordered by name.

**Technical implementation:** AngularJS `$http`, `StudentServlet`, `StudentDAO`, Gson, MySQL `students`.

**User benefit:** Administrators see the complete roster and can update every student in a single page.

**Implementation status:** Implemented and verified through source inspection.

### Feature 02 â€” Present/Absent marking

**Purpose:** Record each student's status for a selected date.

**Description:** Student cards expose Present and Absent controls. A Mark All Present action changes every loaded card to Present.

**How it works:**

1. The user selects a date.
2. Individual status buttons update each client-side student object.
3. Submit serializes `date` and all `studentId/status` pairs.
4. The backend performs the date-scoped replacement.

**Technical implementation:** AngularJS controller state, HTML event bindings, `AttendanceServlet`, JDBC batch operations.

**User benefit:** Status entry is immediate and visible in card highlighting and KPI counters.

**Implementation status:** Implemented and verified through source inspection.

### Feature 03 â€” Atomic date replacement

**Purpose:** Prevent duplicate records for a student on one date.

**Description:** `AttendanceDAO` deletes prior attendance rows for the date before inserting the submitted records.

**How it works:**

1. The DAO obtains a JDBC connection.
2. Auto-commit is disabled.
3. Existing rows for `date` are deleted.
4. Submitted rows are inserted in a batch and committed.

**Technical implementation:** `java.sql.Connection`, prepared statements, `executeBatch`, and MySQL UNIQUE constraint.

**User benefit:** Re-submitting a date replaces rather than duplicates its rows.

**Implementation status:** Implemented and structurally verified; transaction failure behavior is not covered by automated tests.

### Feature 04 â€” Attendance history and date filtering

**Purpose:** Review stored attendance records.

**Description:** The view-records page loads all records or a selected date and renders student, date, and status columns.

**How it works:**

1. The controller switches to the view mode.
2. An optional date parameter is added to the GET request.
3. `ViewAttendanceServlet` delegates to `AttendanceDAO`.
4. Records are returned and rendered in the table.

**Technical implementation:** AngularJS `$http`, `ViewAttendanceServlet`, SQL join and filtering.

**User benefit:** Administrators can audit the whole history or one day.

**Implementation status:** Implemented and verified through source inspection.

### Feature inventory

| Feature | Module | Status | Verification evidence |
|---|---|---|---|
| Student roster | `StudentServlet`, `StudentDAO` | Implemented | GET endpoint and JDBC query |
| Student creation endpoint | `StudentServlet.doPost` | Implemented, no UI | JSON name validation and INSERT |
| Present/Absent marking | `app.js`, `index.html` | Implemented | AngularJS status bindings |
| Batch submission | `AttendanceServlet`, `AttendanceDAO` | Implemented | POST payload and JDBC batch |
| Date filtering | `ViewAttendanceServlet`, `AttendanceDAO` | Implemented | Optional `date` query parameter |
| API discovery root | `ApiRootServlet` | Implemented | `/api/*` JSON endpoint list |
| Responsive styling | `styles.css` | Implemented | Flex/grid rules and 860px breakpoint |

### Supporting capabilities

- Temporary success and error alert feedback.
- Real-time total-student and marked-today counters.
- Date input with browser-local `YYYY-MM-DD` formatting.
- SQL sample queries for attendance totals and student percentages.
- SQL seed data for 49 named students and five past dates.

---

## 6. How It Works

### System execution overview

The deployed WAR is served by Apache Tomcat. Tomcat loads the servlet mappings from `WEB-INF/web.xml`, and the browser opens `index.html`. AngularJS initializes `MainController`, loads students and records, and communicates with relative application-context URLs. Servlets parse JSON or query parameters, call DAOs, and return JSON.

### Primary execution lifecycle

```mermaid
flowchart TD
    A["Start Tomcat and MySQL"] --> B["Deploy or run the WAR"]
    B --> C["Open index.html"]
    C --> D["AngularJS loads students and records"]
    D --> E["Select date and student statuses"]
    E --> F["Submit attendance JSON"]
    F --> G["Validate date and payload in servlet"]
    G --> H["Delete existing date rows"]
    H --> I["Batch insert submitted statuses"]
    I --> J["Commit transaction"]
    J --> K["Reload attendance records"]
    K --> L["Present success or error alert"]
```

### Request processing

1. **Input:** Browser JSON or HTTP query parameters.
2. **Validation:** Student name is trimmed and attendance date must be non-null/non-empty; status defaults to Absent.
3. **Processing:** Servlets convert JSON to models and call DAOs.
4. **Persistence:** JDBC prepared statements insert, delete, join, and query MySQL.
5. **Response:** Gson serializes records or JSON messages.
6. **Error handling:** Servlets return 400 or 500 JSON responses for malformed input or SQL failures; frontend displays generic alerts.

### Component interaction

The browser calls Java servlets directly. `StudentServlet` uses `StudentDAO`; `AttendanceServlet` and `ViewAttendanceServlet` use `AttendanceDAO`; both DAOs use `DBUtil` to open a MySQL connection. Gson handles JSON. There is no REST framework, service container, or ORM.

### Data lifecycle

Seed script execution creates the database and replaces `students` and `attendance` tables. Student rows enter through the SQL seed or `StudentDAO.addStudent`. Attendance rows enter through the batch submission. Reads join attendance to student names. Re-submission deletes rows for the date and inserts the latest batch. There is no soft delete or audit history.

### Failure handling

Invalid student names and malformed JSON return HTTP 400. SQL failures return HTTP 500. Database connection failure from `DBUtil` returns `null` in some paths, while attendance operations expect a connection and can propagate a `SQLException`. The frontend catches HTTP failures and displays an alert.

---

## 7. Technology Stack

### Technology overview

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Language | Java | 21 | Backend models, servlets, DAOs |
| Frontend | AngularJS | 1.8.2 | State and `$http` client |
| Frontend markup | HTML5 | â€” | Application structure |
| Styling | CSS3 | â€” | Layout and visual theme |
| Backend | Java Servlet API | 4.0.1 | HTTP request handling |
| Build | Apache Maven | 3.9+ assumed by documentation | WAR packaging |
| Database | MySQL | 8.0+ assumed for initialization compatibility | Persistent student and attendance storage |
| Database driver | MySQL Connector/J | 9.5.0 | JDBC connection |
| JSON | Gson | 2.10.1 | Servlet JSON conversion |
| Deployment | Apache Tomcat | 9.0+ | WAR runtime |
| Automation | PowerShell | Windows | Local setup helper |

### Programming languages

Java implements the server. HTML and AngularJS implement the SPA views. CSS implements presentation. SQL initializes and queries MySQL. PowerShell packages, copies, and starts portions of the local setup.

### Frontend technologies

The frontend uses AngularJS 1.8.2 loaded from Google's CDN. It has no build tool or package manifest. `index.html` uses `ng-controller`, `ng-repeat`, `ng-show`, `ng-if`, and `ng-click`; `app.js` owns view state and HTTP operations. CSS uses variables, Flexbox, Grid, transitions, and media queries.

### Backend technologies

The backend uses `javax.servlet.http.HttpServlet` subclasses, Gson, direct JDBC, and prepared statements. The DAO layer is the boundary between servlet logic and SQL.

### Database and storage

MySQL stores two tables: `students` and `attendance`. `students` has an ID and name. `attendance` stores student ID, date, and Present/Absent status with a foreign key and a unique student/date key.

### External integrations

| Integration | Purpose | Connection method | Status |
|---|---|---|---|
| Google AngularJS CDN | Loads AngularJS 1.8.2 in the browser | HTTPS script tag | External; requires internet/browser access |
| MySQL at localhost:3306 | Stores application data | MySQL JDBC | Configured as a local XAMPP-style connection |

### Development and build tools

The project uses Maven 3.9-compatible tooling as described in existing documentation, the Maven compiler plugin targeting Java 21, Maven WAR plugin 3.4.0, and Tomcat 7 Maven plugin 2.2. No Maven Wrapper or package lock is included.

---

## 8. Application Preview

### Interface overview

The main interface is a dark dashboard with a top navigation bar and gold/silver accent system. It includes a hero summary card, two counters, a Mark Attendance view, and an Attendance Records view.

### Mark Attendance

**Purpose:** Select a date and mark all loaded students.

**Main elements:**
- Date input.
- Student cards with Present and Absent controls.
- Total Students and Marked Today counters.
- Submit and Mark All Present actions.

**User interaction:** Select the date, change each status or mark everyone present, then submit. The UI displays a success or error alert and reloads records.

### Attendance Records

**Purpose:** Review stored attendance by date or across the full history.

**Main elements:**
- Optional date filter.
- Filter and Clear buttons.
- Attendance table for date, student name, and status.
- Empty-state message.

**User interaction:** Switch to View Records, optionally select a date, and filter. Clear resets the date and retrieves all records.

### Responsive behavior

The stylesheet applies at a `860px` breakpoint and narrows hero, section, action, and filter layouts. The student cards use `auto-fit` and minimum widths, allowing them to wrap based on available viewport width. There are no automated browser or viewport tests.

### Non-visual project preview

The primary API examples are:

```http
GET /attendance-management-system-1.0.0/students
GET /attendance-management-system-1.0.0/view-attendance
GET /attendance-management-system-1.0.0/view-attendance?date=2026-04-06
POST /attendance-management-system-1.0.0/attendance
```

Example attendance payload:

```json
{
  "date": "2026-04-06",
  "records": [
    {
      "studentId": 33,
      "status": "Present"
    }
  ]
}
```

---

## 9. Getting Started

### Prerequisites

Ensure the following are installed:

| Requirement | Minimum version | Purpose |
|---|---|---|
| Java JDK | 21 | Compile the Maven project |
| Apache Maven | 3.9+ documented; Maven 3.x generally compatible | Resolve dependencies and build the WAR |
| MySQL | 8.0+ recommended | Run `attendance_db` |
| Apache Tomcat | 9.0+ | Host the deployed WAR |
| Windows PowerShell | 5.1 or compatible | Run the repository helper script, if used |

Only include prerequisites actually required by the repository.

### Clone the repository

```bash
git clone https://github.com/TheOrionGD/Timatendx.git
cd Timatendx
```

### Install dependencies

```bash
mvn dependency:resolve
```

Maven dependencies are declared in `pom.xml`; this command is optional because `mvn package` resolves them automatically.

### Environment configuration

The repository does not currently read environment variables. `.env.example` confirms that no environment variables were detected.

Database connection settings are compiled in `DBUtil.java`:

```text
jdbc:mysql://localhost:3306/attendance_db?useSSL=false&serverTimezone=UTC
USER=root
PASSWORD=(empty)
```

If MySQL requires credentials, update `DBUtil.java` or add a configuration implementation before deployment. Never commit real credentials.

### Database setup

Initialize MySQL using the SQL script:

```bash
mysql -u root -p < scripts/init_db.sql
```

The script creates `attendance_db`, recreates `students` and `attendance`, seeds the student roster, and inserts sample rows.

### Start the development environment

Build and deploy the WAR:

```bash
mvn clean package
```

Copy `target/attendance-management-system-1.0.0.war` to the Tomcat `webapps` directory, start Tomcat, and open:

```text
http://localhost:8080/attendance-management-system-1.0.0/
```

The repository also contains `run_system.ps1`, but it assumes `D:\XAMPP`, `D:\XAMPP\tomcat`, and `D:\XAMPP\mysql\bin\mysql.exe`. Review those paths before running it.

### Build the application

```bash
mvn clean package
```

The built artifact should be `target/attendance-management-system-1.0.0.war`.

### Run tests

There is no test source directory and no test dependency in `pom.xml`. No verified test command exists.

### Verify installation

After Tomcat starts, verify the following:

```text
http://localhost:8080/attendance-management-system-1.0.0/students
http://localhost:8080/attendance-management-system-1.0.0/view-attendance
```

The first URL should return a JSON student array; the second should return JSON attendance rows or an empty array.

### Troubleshooting

| Problem | Possible cause | Resolution |
|---|---|---|
| Students do not load | Tomcat context name or database differs | Confirm the WAR name/context path and MySQL availability |
| Database connection fails | `DBUtil` credentials or MySQL host is incorrect | Update local connection settings and ensure port 3306 is available |
| `ClassNotFoundException` for MySQL | Connector dependency is missing | Run `mvn clean package` and deploy the rebuilt WAR |
| Unknown database | Initialization script was not run | Execute `scripts/init_db.sql` |
| AngularJS page loads but CDN script is unavailable | Internet or browser CDN access is blocked | Host AngularJS locally or allow the CDN |
| PowerShell deployment copies to the wrong location | Script paths are fixed to `D:\XAMPP` | Edit the script to match the local Tomcat/MySQL installation |

---

## 10. How to Use

### Initial access

Open the deployed application's context root. The browser loads the dark dashboard and AngularJS immediately requests the student and attendance endpoints.

### Authentication workflow

No authentication, registration, login, logout, session, or password recovery workflow is implemented.

### Main application workflow

1. Open the application.
2. Confirm the student list and current counters.
3. Select the attendance date.
4. Set Present or Absent for each student.
5. Submit the batch.
6. Switch to View Records to review or filter the result.

### Mark Attendance

**Purpose:** Create or replace attendance rows for one date.

**Instructions:**

1. Select Mark Attendance.
2. Choose a date.
3. Change student statuses as needed.
4. Optionally select Mark All Present.
5. Select Submit Attendance.

**Expected output:** Success alert and automatic reload of attendance records.

**Error handling:** Missing date or failed HTTP/SQL operations produce a visible error alert.

### View Attendance Records

**Purpose:** Browse attendance history.

**Instructions:**

1. Select View Records.
2. Leave date empty to load all records.
3. Select a date and Filter to narrow results.
4. Select Clear to remove the date filter.

**Expected output:** A table ordered by date descending and student name ascending.

**Error handling:** Request failure displays a generic unable-to-fetch alert; no records shows an empty-state message.

### Role-based operations

| Role | Available actions | Restrictions |
|---|---|---|
| Any deployed application user | View, mark, and submit attendance | No enforced role or authorization |
| Database administrator | Initialize and maintain MySQL | Not part of the application UI |

### Common usage scenarios

**Scenario 1 â€” Mark today's attendance**

The user leaves the default date, changes statuses, and submits. The DAO replaces rows for that date and reloads the history.

**Scenario 2 â€” Correct a previous date**

The user chooses another date, marks all statuses, and submits. Existing rows for that date are deleted and replaced by the new batch.

### Ending a session

There is no application session to log out of. Close the browser tab or stop the Tomcat/MySQL services to end local use.

---

## 11. Project Highlights

### Engineering highlights

- **Three-tier separation:** Servlet, DAO, model, and view responsibilities are separated.
- **Date replacement:** Each submission replaces one date's records instead of adding duplicates.
- **Batch SQL insertion:** Student statuses are submitted as one JDBC batch.
- **Local academic deployment:** Maven generates a WAR and a PowerShell helper covers a local XAMPP-style setup.

### Important implementation decisions

| Decision | Reason | Technical impact |
|---|---|---|
| Direct JDBC instead of JPA | Keep the course implementation transparent | SQL is written directly in DAOs |
| Delete-before-insert | Make submission authoritative for a date | Existing records are replaced in a transaction |
| AngularJS instead of a build-based SPA | Avoid a Node build pipeline | Frontend uses one JavaScript file and CDN AngularJS |
| String date formatting | Avoid timezone conversion issues | Dates use `YYYY-MM-DD` consistently |

### Distinctive capabilities

The application combines a small Java backend with direct SQL and a client-side status grid. It does not use a framework-heavy REST stack; all major request and persistence behavior can be traced in a few source files.

### Engineering challenges

The repository demonstrates handling browser dates, JSON payloads, database uniqueness, batch updates, SQL joins, and local servlet deployment. It also retains local configuration and untested failure paths as known limitations.

### Implementation status summary

| Area | Status | Notes |
|---|---|---|
| Attendance workflow | Implemented | Marking and history views exist |
| Database persistence | Implemented | Direct JDBC with MySQL |
| Authentication | Not implemented | All endpoints are open |
| Automated tests | Not implemented | No test classes or framework |
| Deployment automation | Partial | PowerShell script uses hard-coded Windows paths |
| External configuration | Missing | Database settings are hard-coded |

---

## 12. Technical Overview

### Project structure

```text
Timatendx/
|
â”œâ”€â”€ pom.xml
â”œâ”€â”€ .env.example
â”œâ”€â”€ run_system.ps1
â”œâ”€â”€ scripts/
â”‚   â””â”€â”€ init_db.sql
â”œâ”€â”€ src/
â”‚   â””â”€â”€ main/
â”‚       â”œâ”€â”€ java/com/ams/
â”‚       â”‚   â”œâ”€â”€ dao/
â”‚       â”‚   â”‚   â”œâ”€â”€ AttendanceDAO.java
â”‚       â”‚   â”‚   â””â”€â”€ StudentDAO.java
â”‚       â”‚   â”œâ”€â”€ model/
â”‚       â”‚   â”‚   â”œâ”€â”€ AttendanceRecord.java
â”‚       â”‚   â”‚   â””â”€â”€ Student.java
â”‚       â”‚   â”œâ”€â”€ servlets/
â”‚       â”‚   â”‚   â”œâ”€â”€ ApiRootServlet.java
â”‚       â”‚   â”‚   â”œâ”€â”€ AttendanceServlet.java
â”‚       â”‚   â”‚   â”œâ”€â”€ StudentServlet.java
â”‚       â”‚   â”‚   â””â”€â”€ ViewAttendanceServlet.java
â”‚       â”‚   â””â”€â”€ util/
â”‚       â”‚       â””â”€â”€ DBUtil.java
â”‚       â””â”€â”€ webapp/
â”‚           â”œâ”€â”€ WEB-INF/web.xml
â”‚           â”œâ”€â”€ css/styles.css
â”‚           â”œâ”€â”€ js/app.js
â”‚           â”œâ”€â”€ favicon.png
â”‚           â”œâ”€â”€ index.html
â”‚           â””â”€â”€ landing.html
â””â”€â”€ README.md
```

### Module responsibilities

| Module | Responsibility | Main implementation |
|---|---|---|
| Browser controller | View state, HTTP requests, alert timing | `src/main/webapp/js/app.js` |
| Main view | Marking and history interface | `src/main/webapp/index.html` |
| Servlet layer | Validate HTTP input and return JSON | `src/main/java/com/ams/servlets` |
| DAO layer | Execute JDBC SQL | `src/main/java/com/ams/dao` |
| Models | Represent student and attendance records | `src/main/java/com/ams/model` |
| Database utility | Load MySQL driver and open connections | `src/main/java/com/ams/util/DBUtil.java` |

### Internal architecture

The frontend and backend communicate over HTTP. Servlets do not contain direct SQL except for response handling; DAOs contain SQL and transaction behavior. `DBUtil` centralizes MySQL connection settings.

### Data flow

Student list: browser â†’ `StudentServlet` â†’ `StudentDAO` â†’ MySQL â†’ JSON â†’ AngularJS.

Attendance submission: browser JSON â†’ `AttendanceServlet` â†’ `AttendanceDAO` â†’ delete/insert transaction â†’ MySQL â†’ success JSON.

Attendance view: browser query parameter â†’ `ViewAttendanceServlet` â†’ `AttendanceDAO` â†’ joined MySQL result â†’ JSON â†’ AngularJS table.

### API interaction

The frontend calls context-prefixed absolute URLs such as `/attendance-management-system-1.0.0/students`. This matches the WAR artifact name, but a different context path or Maven Tomcat configuration requires updating `app.js`.

### Database interaction

The schema has a primary-key student ID, a student name, and an attendance table with a foreign key and unique `(student_id, date)` pair. `AttendanceDAO` uses `java.sql.Date`, while the frontend and DAO pass date strings in `YYYY-MM-DD`.

### State and processing

AngularJS stores view mode, date values, students, records, alerts, and submission state in `MainController`. There is no Redux-style store or browser persistence. Database state is the source of truth for roster and history.

### Configuration management

The Maven build, servlet mappings, stylesheet, database connection, and Tomcat context are configured directly in source files or `pom.xml`. `.env.example` is only a no-variable placeholder.

### Important implementation constraints

- Java 21 is explicitly required by Maven compiler configuration.
- MySQL must be available at localhost port 3306.
- Frontend URLs assume the WAR context name.
- AngularJS requires CDN access unless hosted locally.
- The application has no migrations, seed guard, or schema versioning beyond `init_db.sql`.

---

## 13. Security and Reliability

### Authentication

No authentication mechanism is implemented. The application is open to any user who can reach the deployed context.

### Authorization

No roles or access checks exist. All servlet endpoints are callable anonymously.

### Input validation

Student names are checked for null or blank values. Attendance payload date and malformed JSON receive basic checks. Status values default to Absent, but the servlet does not independently validate all status values against the database ENUM before DAO execution.

### Secret management

Database credentials are hard-coded in `DBUtil.java`. The user name is `root`, and the password is empty. No secret manager or environment-variable support is implemented.

### Data protection

MySQL uses a foreign key and unique constraint. Prepared statements protect SQL parameters from ordinary string concatenation. The connection is configured with `useSSL=false`.

### Error handling

Servlets convert SQL exceptions and malformed JSON to JSON error responses. The client catches failed HTTP calls and displays text. `DBUtil` logs connection failures and prints stack traces.

### Dependency security

No dependency vulnerability scan or dependency lock workflow is present. Maven resolves declared library versions, but the repository does not include a security test report.

### Reliability considerations

The attendance transaction disables auto-commit and commits after batch insertion. Try-with-resources closes statements and connections. The application does not implement retries, health checks, backups, metrics, or graceful shutdown.

### Known limitations

- No authentication or authorization.
- No externalized secret or environment configuration.
- No explicit transaction rollback in the DAO source.
- No automated test suite.
- No access-control headers or CSRF protection.
- No production HTTPS or TLS database configuration.
- No audit log for overwritten attendance rows.

---

## 14. Testing and Deployment

### Testing strategy

No automated testing strategy or test framework is implemented. Verification of this README was limited to source inspection and repository structure; project code was not executed.

### Test inventory

| Test area | Framework or method | Coverage | Verification status |
|---|---|---|---|
| Java unit tests | None | No classes found | Not implemented |
| Servlet tests | None | No classes found | Not implemented |
| Frontend tests | None | No test runner found | Not implemented |
| SQL initialization | Manual | No automated verification | Partially documented |
| HTTP endpoints | Manual/undocumented | No test suite | Not implemented |

### Execute tests

No verified test command exists. `pom.xml` has no JUnit or other test dependency.

### Build verification

```bash
mvn clean package
```

This is the repository's Maven build command for producing a WAR.

### CI/CD

No `.github/workflows`, Jenkinsfile, Dockerfile, or equivalent CI/CD configuration was found.

### Deployment architecture

The documented deployment is a Windows/local Tomcat runtime with MySQL. The WAR contains Java classes and web resources. `run_system.ps1` copies the built artifact into a Tomcat `webapps` directory.

### Deployment procedure

1. Start MySQL and initialize `scripts/init_db.sql`.
2. Run `mvn clean package`.
3. Copy `target/attendance-management-system-1.0.0.war` to Tomcat's `webapps` directory.
4. Start Tomcat and open `/attendance-management-system-1.0.0/`.

### Operational verification

Check the `/students` and `/view-attendance` endpoints for JSON responses. Open the browser dashboard and confirm that roster cards and the records view render.

### Deployment limitations

The deployment procedure is not containerized or cloud-automated. The helper script contains machine-specific paths and Maven/Tomcat assumptions that must be updated for each environment.

---

## 15. Future Improvements

### Planned technical improvements

1. **Externalize database configuration:** Move JDBC URL, user, password, and SSL settings to environment variables or a local properties file.
2. **Add authentication and authorization:** Restrict marking and administrative operations to authenticated roles.
3. **Add automated tests:** Cover DAO transactions, servlet validation, JSON responses, and browser workflows.

### Architecture improvements

Replace hard-coded context URLs with context-relative requests, centralize HTTP error handling, add a transaction rollback in exception paths, and introduce configuration and migrations. Separate the frontend from the WAR if a modern build pipeline is adopted.

### Feature improvements

Add student create/edit/delete controls, attendance export, class and department grouping, reporting summaries, and role-specific dashboards.

### Testing improvements

Add JUnit and Mockito for Java classes, MockServlet environments for endpoints, MySQL integration tests, and a browser test for AngularJS interactions.

### Security improvements

Enable TLS for browser and database connections, remove blank credentials, validate all status values, add CSRF protection if sessions are introduced, and add dependency/secret scanning.

### Lessons Learned

This semester project taught us that developing a complete application requires more than understanding individual programming concepts. It requires combining requirements, architecture, database design, HTTP behavior, frontend state, integration, and local deployment.

The repository provides an example of date handling, transaction safety, direct JDBC, JSON serialization, and batch browser submission. It also demonstrates the importance of configuration and testing: the core workflow is understandable, but hard-coded credentials, context-specific URLs, and missing automated tests limit production readiness.

---

## 16. Skills Demonstrated

### Technical skills

| Skill | Application in this project | Evidence |
|---|---|---|
| Java Servlet development | Implemented HTTP endpoints | `src/main/java/com/ams/servlets` |
| JDBC and SQL | Query and batch-write MySQL | `StudentDAO.java`, `AttendanceDAO.java` |
| AngularJS | Managed view state and HTTP calls | `src/main/webapp/js/app.js` |
| HTML and CSS | Built accessible controls and responsive cards | `index.html`, `styles.css` |
| Maven | Defined dependencies and WAR packaging | `pom.xml` |
| SQL schema design | Defined constraints and seed data | `scripts/init_db.sql` |

### Engineering skills

- Separating HTTP, business data access, models, and presentation.
- Using prepared statements and JDBC transactions.
- Filtering and joining relational attendance data.
- Handling malformed input and SQL failures.
- Documenting setup and architecture for academic collaboration.

### Problem-solving

The implementation uses a date-scoped delete-and-insert strategy to solve duplicate attendance submission. The frontend normalizes date values to `YYYY-MM-DD` so local browser timezone handling does not shift the stored date.

### Practical development experience

The repository demonstrates a complete Maven WAR build, a Tomcat deployment path, MySQL initialization, JSON APIs, and a browser user workflow. It also demonstrates that deployment automation and automated verification are areas for future work.

---

## 17. Author Profile

### Project author

**TheOrionGD**

The repository is maintained under the TheOrionGD GitHub identity. The supplied course information identifies Grish Narayanan and Godfrey as project contributors. Commit metadata also shows OrionGD/Godfrey T R activity.

### Profiles

- GitHub: [https://github.com/TheOrionGD](https://github.com/TheOrionGD)
- LinkedIn: [https://www.linkedin.com/in/theoriongd/](https://www.linkedin.com/in/theoriongd/)

### Project contribution

The available repository evidence does not map every source file to an individual author. It confirms TheOrionGD as the current maintainer identity and includes contributions represented in the repository and supplied course text.

### Repository contributors

- **Grish Narayanan** â€” Supplied project contributor name.
- **Godfrey T R** â€” Supplied project contributor name and confirmed in verified Git author metadata.
- **TheOrionGD / OrionGD** â€” GitHub identity and commit author for repository organization and project renaming.

---

## 18. License and Acknowledgements

### License

This project is distributed under the **MIT License**.

See the [LICENSE](LICENSE) file for complete licensing terms.

### Third-party acknowledgements

| Resource | Purpose | Attribution or license |
|---|---|---|
| AngularJS 1.8.2 | Browser SPA state and HTTP calls | AngularJS, loaded from Google CDN |
| Gson 2.10.1 | Java JSON serialization | Google Gson, Apache 2.0 |
| MySQL Connector/J 9.5.0 | JDBC database connectivity | Oracle/MySQL open-source connector |
| Java Servlet API 4.0.1 | HTTP servlet runtime | Java EE / Servlet API |

### Assets and references

- [src/main/webapp/favicon.png](src/main/webapp/favicon.png) â€” the repository's only verified image asset.
- [LICENSE](LICENSE) â€” MIT license terms.
- [pom.xml](pom.xml) â€” dependency and build declarations.
- [scripts/init_db.sql](scripts/init_db.sql) â€” schema and seed data.

### Final note

Timatendx Workforce is a complete, source-level academic attendance prototype. It demonstrates a functional student roster, date-based batch replacement, MySQL persistence, and a responsive dark-themed browser interface. Authentication, automated testing, production configuration, CI/CD, and containerized deployment remain outside the verified implementation.

### Project documentation

- [Product Requirements](PRD.md)
- [UI/UX Design](DESIGN.md)
- [Technology Stack](TECH_STACK.md)
- [Development Tasks](TASK.md)
- [Architecture](ARCHITECTURE.md)
- [Database Schema](DATABASE_SCHEMA.md)
- [API Documentation](API_DOCUMENTATION.md)
- [User Flows](USER_FLOW.md)
- [Acceptance Criteria](ACCEPTANCE_CRITERIA.md)
- [Environment Template](.env.example)
- [Contributing](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [License](LICENSE)

---

<p align="center">
  <sub>Powered by Java 21, Maven, Java Servlets, MySQL, AngularJS, and CSS Â· Developed and maintained by <a href="https://github.com/TheOrionGD">TheOrionGD</a></sub>
</p>

<p align="center">
  <sub>Part of TheOrionGD Product Line Â· Timatendx Workforce</sub>
</p>

---

## Academic Course Context

This project was built for the following academic course/milestone:

| Field | Details |
|---|---|
| **Semester** | SEM-6 |
| **Course Code** | `CSB1321 / CSB1331` |
| **Course Name** | Web Technology & Web Technology Laboratory |
| **Credits** | 3 + 1 |
| **Result / Status** | B+ / A+ (Pass) |

---

## 19. Academic Course Mapping

This project was developed as part of the academic coursework undertaken during the Bachelor of Engineering in Computer Science and Engineering.

| Academic Detail | Information |
|---|---|
| Semester | SEM-6 |
| Course Code | CSB1321 |
| Course Name | Web Technology |
| Project Directory | Timatendx |

### Academic Context

Timatendx implements **Web Technology (`CSB1321`)** using a classic three-tier Java web architecture: an AngularJS 1.8.2 + HTML/CSS frontend, Java Servlet HTTP endpoints (`/students`, `/attendance`, `/view-attendance`), and JDBC DAO classes (`AttendanceDAO`) backed by MySQL `attendance_db` packaged as a Maven WAR.

### Concepts Applied

- Three-Tier Web Architecture (AngularJS presentation layer, Java Servlet controller layer, JDBC DAO data layer)
- HTTP & JSON Request/Response Handling (REST-style servlet endpoints for roster retrieval and batch attendance submission)
- Transactional Database Persistence (JDBC auto-commit disabled in `AttendanceDAO` for atomic date-scoped batch replacement)
