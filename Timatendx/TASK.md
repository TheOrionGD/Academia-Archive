# Development Task Tracking

## Status definitions

- **Completed:** Source implementation exists and is traced.
- **Partial:** Implemented but incomplete or environment-dependent.
- **Pending:** Not implemented.
- **Runtime-unverified:** No execution or automated test evidence.

## 1. Progress

| ID | Area | Status | Evidence | Next action |
|---|---|---|---|---|
| T-01 | Student roster retrieval | Completed | `StudentServlet`, `StudentDAO` | Add integration test |
| T-02 | Student POST endpoint | Completed, no UI | `StudentServlet.doPost` | Decide whether to expose it |
| T-03 | Attendance marking UI | Completed | `index.html`, `app.js` | Add browser test |
| T-04 | Attendance batch | Partial | `AttendanceDAO.saveAttendance` | Add rollback and validation |
| T-05 | Attendance history/filter | Completed | `ViewAttendanceServlet` | Add integration test |
| T-06 | Responsive CSS | Partial | `styles.css` | Verify at target widths |
| T-07 | Maven WAR build | Runtime-unverified | `pom.xml` | Run in configured environment |
| T-08 | Database initialization | Completed source-wise | `scripts/init_db.sql` | Add migration strategy |
| T-09 | Authentication | Pending | No source implementation | Add login design |
| T-10 | Authorization | Pending | No access checks | Protect endpoints |
| T-11 | Automated tests | Pending | No test sources/dependencies | Add JUnit and integration tests |
| T-12 | CI/CD | Pending | No workflow files | Add build workflow |
| T-13 | Environment configuration | Pending | No environment variables detected | Refactor `DBUtil` |
| T-14 | Project documentation | Completed | Repository Markdown files | Keep cross-references synchronized |

## 2. Known defects

| Priority | Severity | Item | Evidence |
|---|---|---|---|
| High | High | Blank password and hard-coded root credentials | [DBUtil.java](src/main/java/com/ams/util/DBUtil.java) |
| High | High | No authentication or authorization | No security or servlet checks |
| High | Medium | Attendance DAO has no explicit rollback | [AttendanceDAO.java](src/main/java/com/ams/dao/AttendanceDAO.java) |
| High | Medium | Invalid status is not validated by servlet | SQL ENUM rejects invalid database values |
| Medium | Medium | Frontend assumes fixed WAR context | [app.js](src/main/webapp/js/app.js) |
| Medium | Medium | `/api/*` names advertise routes that are not mapped | [ApiRootServlet.java](src/main/java/com/ams/servlets/ApiRootServlet.java), [web.xml](src/main/webapp/WEB-INF/web.xml) |
| Medium | Medium | PowerShell helper assumes `D:\XAMPP` | [run_system.ps1](run_system.ps1) |
| Medium | Low | AngularJS requires external CDN | [index.html](src/main/webapp/index.html) |
| Low | Medium | No automated tests | No test directory/dependency |

## 3. Technical debt

- Externalize database configuration.
- Centralize JSON error handling.
- Add status validation.
- Add transaction rollback and connection null checks.
- Replace fixed context URLs.
- Separate static assets from context assumptions.
- Add schema migrations instead of destructive table drops.
- Verify whether deterministic seed attendance is required.

## 4. Dependencies

1. Authentication before role authorization.
2. Database configuration before portable deployment.
3. Environment configuration before production deployment.
4. Servlet validation before security tests.
5. Rollback implementation before reliability tests.
6. Context URL correction before alternate deployment testing.

## 5. Suggested next actions

1. Add JUnit tests for DAOs and servlets.
2. Add explicit rollback and invalid-payload checks.
3. Replace hard-coded JDBC settings with a verified configuration mechanism.
4. Add authentication and authorization design before endpoint protection.
5. Remove or correct the `/api/*` route mismatch.
6. Add a container-independent build/deployment guide.
