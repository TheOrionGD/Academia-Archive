# Product Requirements Document

## 1. Product overview

**Timatendx Workforce** is an academic Java web application for recording and reviewing student attendance. It provides one student roster, date-based attendance entry, batch submission, and date-filtered attendance history.

**Current category:** Implemented local web prototype.  
**Repository:** [TheOrionGD/Timatendx](https://github.com/TheOrionGD/Timatendx)  
**Related documentation:** [README](README.md), [Architecture](ARCHITECTURE.md), [Database](DATABASE_SCHEMA.md), [API](API_DOCUMENTATION.md), [User flows](USER_FLOW.md)

## 2. Problem statement

Manual or ad hoc attendance capture can create duplicate records or make a roster's status ambiguous for a session date. Timatendx provides a browser interface in which every loaded student is assigned Present or Absent, with the complete set submitted for a selected date.

## 3. Objectives

1. Display a student roster in alphabetical name order.
2. Allow each student to be marked Present or Absent for a date.
3. Replace existing attendance rows for a date with the submitted batch.
4. Display all attendance records or filter them by date.
5. Package the application as a Maven WAR for Apache Tomcat.

## 4. Target users

| Persona | Verified need | Implemented support |
|---|---|---|
| Faculty or laboratory administrator | Record attendance for a date | Student cards and date input |
| Academic course reviewer | Inspect a complete Java web example | Servlet, DAO, JDBC, SQL, AngularJS source |
| Local system administrator | Initialize and deploy a local instance | MySQL SQL script and PowerShell helper |

No role-specific authenticated personas are implemented.

## 5. Functional requirements

| ID | Requirement | Status | Verification |
|---|---|---|---|
| FR-01 | Load all student rows | Implemented | `StudentDAO.getAllStudents()` |
| FR-02 | Add a student by name | Implemented endpoint, no UI | `POST /students` |
| FR-03 | Mark individual student status | Implemented | AngularJS status controls |
| FR-04 | Mark all loaded students Present | Implemented | `markAllPresent()` |
| FR-05 | Submit a date and roster batch | Implemented | `POST /attendance` |
| FR-06 | Replace prior records for a date | Implemented | Delete then batch insert transaction |
| FR-07 | Load all attendance or filter by date | Implemented | `GET /view-attendance` |
| FR-08 | Discover advertised API names | Partially implemented | `/api/*` returns route-name strings |
| FR-09 | Authenticate users | Not implemented | No login or session code |
| FR-10 | Authorize roles | Not implemented | No access checks |

## 6. Non-functional requirements

| Area | Requirement | Status |
|---|---|---|
| Runtime | Java 21 Maven build | Implemented in `pom.xml` |
| Database | MySQL-compatible JDBC storage | Implemented |
| Deployment | Apache Tomcat WAR | Implemented in build configuration |
| Browser layout | Flexible and responsive | Source implementation at a 860px breakpoint |
| JSON format | Gson-servlet JSON responses | Implemented |
| Transaction safety | Delete and insert as one JDBC transaction | Implemented; rollback is not explicit |
| Automated testing | Repeatable unit/integration tests | Not implemented |
| Security | Authentication, authorization, secret externalization | Not implemented |
| Availability | Health checks and monitoring | Not implemented |

## 7. User stories and use cases

- As an administrator, I can select a date so attendance is associated with that date.
- As an administrator, I can mark a student Present or Absent.
- As an administrator, I can mark every loaded student Present.
- As an administrator, I can submit all statuses and receive success or failure feedback.
- As an administrator, I can filter attendance history by date.
- As an administrator, I can clear the date filter and view all records.
- As a reviewer, I can inspect the Servlet/DAO/JDBC implementation.

## 8. Product scope

**Included**

- Student and attendance entities.
- Four named servlet mappings.
- MySQL seed script.
- AngularJS and CSS browser interface.
- Maven WAR and local PowerShell helper.

**Not implemented**

- Authentication or authorization.
- Student edit/delete UI.
- Attendance percentages or reporting UI.
- Export or print features.
- Timetables, classes, departments, payroll, or leave.
- Automated tests and CI/CD.

## 9. Dependencies and constraints

- Java 21 compiler target.
- `javax.servlet-api` 4.0.1 is provided by the server.
- Gson 2.10.1.
- MySQL Connector/J 9.5.0.
- MySQL at `localhost:3306`, database `attendance_db`.
- Apache Tomcat for deployment.
- AngularJS 1.8.2 loaded from Google CDN.
- Frontend URLs assume `/attendance-management-system-1.0.0`.

## 10. Success criteria

1. A GET for `/students` returns student JSON ordered by name.
2. A POST for `/attendance` with a date and records replaces rows for that date.
3. A GET for `/view-attendance` returns records.
4. A date query parameter limits returned records.
5. A Maven package produces `attendance-management-system-1.0.0.war`.

These criteria are not runtime-verified because the repository has no test suite and project code was not executed for this documentation.

## 11. Implementation status

| Status | Meaning |
|---|---|
| Implemented | Present in source and internally traced |
| Partially implemented | Endpoint, script, or UI exists with unresolved gaps |
| Unverified | Not established by automated or runtime tests |
| Planned | Proposed in this document, absent from source |

See [TASK.md](TASK.md) for progress and remaining work.
