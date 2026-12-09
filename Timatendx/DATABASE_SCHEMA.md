# Database Schema

## 1. Technology

The project uses MySQL database `attendance_db`, direct JDBC in [DBUtil.java](src/main/java/com/ams/util/DBUtil.java), and DAO classes. No ORM or migration framework is configured.

Initialization: [scripts/init_db.sql](scripts/init_db.sql).

## 2. Configuration

| Setting | Verified value |
|---|---|
| JDBC URL | `jdbc:mysql://localhost:3306/attendance_db?useSSL=false&serverTimezone=UTC` |
| User | `root` |
| Password | Empty in source |
| SSL | Disabled |
| Server time zone | UTC |

These values are hard-coded. [.env.example](.env.example) confirms no environment variables are currently read.

## 3. Entity relationship

```mermaid
erDiagram
    STUDENTS ||--o{ ATTENDANCE : has
    STUDENTS {
        INT id PK
        VARCHAR_120 name
    }
    ATTENDANCE {
        INT id PK
        INT student_id FK
        DATE date
        ENUM status
    }
```

## 4. `students`

| Column | Type | Constraints | Required |
|---|---|---|---|
| `id` | `INT` | `AUTO_INCREMENT`, primary key | Yes |
| `name` | `VARCHAR(120)` | `NOT NULL` | Yes |

DAO operations:

- Select all IDs/names ordered by name.
- Insert a trimmed name.

## 5. `attendance`

| Column | Type | Constraints | Required |
|---|---|---|---|
| `id` | `INT` | `AUTO_INCREMENT`, primary key | Yes |
| `student_id` | `INT` | `NOT NULL`, foreign key, unique with `date` | Yes |
| `date` | `DATE` | `NOT NULL`, unique with `student_id` | Yes |
| `status` | `ENUM('Present','Absent')` | `NOT NULL` | Yes |

## 6. Relationships

- `attendance.student_id` references `students.id`.
- `ON DELETE CASCADE` removes attendance when a student is deleted.
- `UNIQUE (student_id, date)` permits only one attendance row per student/date pair.

## 7. Queries

History query joins attendance to student names:

```sql
FROM attendance a
JOIN students s ON s.id = a.student_id
```

It optionally adds `WHERE a.date = ?`, then orders by date descending and name ascending.

## 8. Validation

- Student name must be non-null and non-empty in the servlet.
- Attendance date must be non-null/non-empty and parseable.
- Attendance status defaults to `Absent` when null.
- SQL ENUM limits stored status values to Present or Absent.
- Student and attendance IDs are integers.

## 9. Lifecycle

1. `init_db.sql` creates the database and drops/recreates tables.
2. It inserts the named student rows.
3. It inserts sample attendance for five dates.
4. The frontend loads students.
5. Attendance submission deletes rows for the date.
6. Submitted rows are batch-inserted.
7. History reads join student names.

## 10. Transaction

`AttendanceDAO.saveAttendance()` disables auto-commit, deletes existing date rows, batch inserts submitted rows, and commits. The source does not explicitly call rollback.

## 11. Seed data

The script seeds 49 named students and randomized Present/Absent attendance for `2026-04-02` through `2026-04-06`.

## 12. Integrity considerations

- Unique student/date rows prevent duplicates.
- Cascade deletion maintains referential integrity.
- The seed script is destructive.
- No audit table records replaced attendance.
- No migration or schema-version table is implemented.
- Runtime data behavior is unverified.
