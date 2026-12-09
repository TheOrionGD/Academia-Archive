# Technology Stack

## 1. Overview

| Area | Technology | Verified version or state | Purpose |
|---|---|---|---|
| Language | Java | 21 | Server implementation |
| Frontend | HTML5 | — | Page structure |
| Frontend library | AngularJS | 1.8.2 | State and HTTP calls |
| Styling | CSS3 | — | Responsive theme |
| Backend | Java Servlet API | 4.0.1, provided scope | HTTP endpoints |
| JSON | Gson | 2.10.1 | JSON conversion |
| Database | MySQL | 8.0+ recommended | Data persistence |
| JDBC driver | MySQL Connector/J | 9.5.0 | Database connection |
| Build | Apache Maven | 3.9+ documented | Dependency resolution and WAR |
| Server | Apache Tomcat | 9.0+ documented | WAR deployment |
| Automation | Windows PowerShell | — | Local setup helper |

Evidence: [pom.xml](pom.xml), [index.html](src/main/webapp/index.html), [scripts/init_db.sql](scripts/init_db.sql).

## 2. Programming languages

- Java: models, servlets, DAOs, JDBC utility.
- HTML: application and landing pages.
- JavaScript: AngularJS controller.
- CSS: layout and visual identity.
- SQL: schema and seed data.
- PowerShell: local setup.

## 3. Frontend

AngularJS is loaded from Google's CDN in [index.html](src/main/webapp/index.html). There is no Node.js package manifest, bundler, transpiler, or Angular route module.

## 4. Backend

- `javax.servlet.http.HttpServlet`.
- Gson.
- Direct JDBC with prepared statements.
- Maven WAR packaging.
- `tomcat7-maven-plugin` 2.2 is declared but deployment was not runtime-verified.

## 5. Database

MySQL `attendance_db` stores `students` and `attendance`. JDBC details are hard-coded in [DBUtil.java](src/main/java/com/ams/util/DBUtil.java). No ORM or migration framework is used.

## 6. Authentication

Not implemented. No security framework, OAuth, JWT, session login, or password table is present.

## 7. AI/ML

Not applicable. No AI/ML dependency or integration exists.

## 8. External integrations

| Integration | State |
|---|---|
| Google AngularJS CDN | Configured by script tag |
| Local MySQL | Configured and runtime-unverified |
| Apache Tomcat | Deployment target and runtime-unverified |

No external business API or webhook is integrated.

## 9. Build tools

- Maven Compiler Plugin 3.11.0.
- Maven WAR Plugin 3.4.0.
- Tomcat 7 Maven Plugin 2.2.
- PowerShell helper.
- No Maven Wrapper.
- No test dependency.
- No linter or formatter configuration.

## 10. Infrastructure

Only local Windows/XAMPP-style deployment is documented. No Docker, Kubernetes, cloud platform, CI/CD workflow, or monitoring system is present.

## 11. Verification status

- **Configured:** Maven dependencies/plugins and servlet mappings.
- **Source-verified:** Java, JavaScript, HTML, CSS, SQL.
- **Runtime-unverified:** Build, database connection, Tomcat deployment, endpoints, and browser layout.
