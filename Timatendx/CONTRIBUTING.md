# Contributing

## 1. Prerequisites

- Java JDK 21.
- Maven 3.9 or a compatible Maven 3.x installation.
- MySQL 8.0 or compatible server.
- Apache Tomcat 9.0 or compatible for deployment.
- Windows PowerShell only if using [run_system.ps1](run_system.ps1).

## 2. Development setup

Clone and enter the repository:

```bash
git clone https://github.com/TheOrionGD/Timatendx.git
cd Timatendx
```

Initialize MySQL:

```bash
mysql -u root -p < scripts/init_db.sql
```

Build:

```bash
mvn clean package
```

Deploy `target/attendance-management-system-1.0.0.war` to Tomcat's `webapps` directory. Open:

```text
http://localhost:8080/attendance-management-system-1.0.0/
```

The PowerShell helper uses hard-coded `D:\XAMPP` paths and requires review before use.

## 3. Repository workflow

No branch naming convention or pull-request automation is defined in the repository. Use descriptive branches and focused pull requests unless maintainers establish a convention.

## 4. Coding standards

- Follow the existing Java package structure under `src/main/java/com/ams`.
- Keep servlet parsing and HTTP status behavior separate from DAO SQL.
- Use try-with-resources for JDBC resources.
- Keep student and attendance JSON fields consistent with model getters.
- Keep HTML, CSS, and AngularJS changes consistent with the existing dark silver/gold interface.

No formatter or linter configuration is present.

## 5. Commit conventions

No enforced commit convention exists. Use concise, descriptive commits that explain the behavioral change.

## 6. Issues and feature proposals

Report defects and proposals through [GitHub Issues](https://github.com/TheOrionGD/Timatendx/issues). Include:

- Reproduction steps.
- Relevant endpoint or module.
- Expected behavior.
- Actual behavior.
- Environment details.

## 7. Pull requests

A pull request should:

- Address one change.
- Identify source files and documentation changed.
- Avoid committing real database credentials or secrets.
- Describe manual verification performed.
- Update relevant Markdown files for endpoint, schema, or UI changes.
- Add tests if test infrastructure is introduced.

## 8. Testing requirements

No automated test framework is currently configured. A change that introduces tests should declare the framework in `pom.xml` and document the exact command. Do not claim a test passed unless it was executed.

## 9. Documentation

Keep these documents synchronized:

- [README](README.md)
- [PRD](PRD.md)
- [Design](DESIGN.md)
- [Technology](TECH_STACK.md)
- [Tasks](TASK.md)
- [Architecture](ARCHITECTURE.md)
- [Database](DATABASE_SCHEMA.md)
- [API](API_DOCUMENTATION.md)
- [User flows](USER_FLOW.md)
- [Acceptance criteria](ACCEPTANCE_CRITERIA.md)
