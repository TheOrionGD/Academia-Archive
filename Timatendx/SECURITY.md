# Security Policy

## 1. Supported versions

The repository contains no formal released version or support table. The only Maven project version is `1.0.0`; it is not documented as a security support commitment.

## 2. Security architecture

The application uses:

- Java Servlet endpoints.
- Direct JDBC with prepared statements.
- A MySQL foreign key and unique constraint.
- Gson JSON serialization.

There is no authentication or authorization framework.

## 3. Implemented controls

| Control | Implementation |
|---|---|
| Prepared SQL | DAOs use `PreparedStatement` |
| Transaction | Attendance insert uses disabled auto-commit and commit |
| Student/date uniqueness | `UNIQUE (student_id, date)` |
| Referential integrity | Foreign key with cascade delete |
| Basic student validation | Non-null/non-blank name |
| Basic attendance date validation | Non-null/non-empty date and `java.sql.Date.valueOf` |
| JSON failure responses | Servlets set HTTP 400 or 500 |

## 4. Authentication and authorization

No authentication, login, roles, permission checks, session handling, CSRF protection, or API authorization is implemented.

## 5. Secret management

[DBUtil.java](src/main/java/com/ams/util/DBUtil.java) hard-codes:

- Host: `localhost:3306`
- User: `root`
- Password: empty

No environment variable or secret manager is implemented. [.env.example](.env.example) contains no live secret-bearing variables.

Do not disclose real credentials or tokens in issues or pull requests.

## 6. Vulnerability reporting

Report suspected vulnerabilities privately only if the maintainers provide a private channel. No security email or private disclosure channel is present in the repository.

Until a private channel is established, use [GitHub Issues](https://github.com/TheOrionGD/Timatendx/issues) and avoid posting exploitable secrets, credentials, or proof that could enable misuse. Clearly mark the report with a security summary and affected source file.

## 7. Responsible disclosure

- Do not access data beyond what is needed to demonstrate impact.
- Do not intentionally disrupt the service.
- Do not publish private credentials.
- Allow the maintainer time to respond and patch.
- Describe reproduction steps, scope, and expected/observed behavior.

## 8. Known limitations

- Open anonymous endpoints.
- No role or authorization checks.
- Hard-coded database credentials.
- Database SSL is disabled.
- No explicit attendance transaction rollback.
- No status validation in the servlet before SQL/JDBC.
- No dependency vulnerability scanning.
- No CI/CD security checks.
- No CSRF, CORS, rate limiting, or security headers.
- No audit log for overwritten attendance.

## 9. Configuration considerations

Before production use:

1. Externalize database settings.
2. Use a non-root database account with least privilege.
3. Require TLS for database and browser connections.
4. Introduce authentication and authorization.
5. Add server-side status validation.
6. Add transaction rollback and integration tests.
7. Add dependency and secret scanning.

See [TASK.md](TASK.md) for tracked work.
