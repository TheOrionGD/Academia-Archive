# Database Schema Documentation — Hostelvor

> **Related Documentation:** [README.md](README.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

---

## 1. Database Technology and Configuration

- **Engine:** MySQL (`gd_hms`)
- **Schema File:** [services/database/gd_hms.sql](services/database/gd_hms.sql)
- **Connection Config (`app/db_helper.py`):** `host="localhost"`, `user="root"`, `password=""`, `database="gd_hms"`, port `3306`.

---

## 2. Tables and Entities

### `users`
Stores login credentials and profile information for all users.

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `user_id` | `INT(11)` | `NOT NULL AUTO_INCREMENT`, `PRIMARY KEY` | Unique user ID |
| `username` | `VARCHAR(50)` | `NOT NULL UNIQUE` | Login username |
| `password` | `VARCHAR(255)` | `NOT NULL` | SHA-256 hex digest |
| `role` | `ENUM('warden', 'hosteller')` | `NOT NULL` | Access role |
| `first_name` | `VARCHAR(50)` | `NOT NULL` | First name |
| `last_name` | `VARCHAR(50)` | `DEFAULT NULL` | Last name |
| `email` | `VARCHAR(100)` | `NOT NULL UNIQUE` | Email address |
| `phone_number` | `VARCHAR(15)` | `DEFAULT NULL` | Contact number |
| `year_of_study` | `INT(11)` | `DEFAULT NULL` | Academic year |
| `department` | `VARCHAR(100)` | `DEFAULT NULL` | Department |
| `hostel_name` | `VARCHAR(50)` | `DEFAULT NULL` | Hostel name |
| `room_number` | `VARCHAR(10)` | `DEFAULT NULL` | Room number |
| `DOB` | `DATE` | `DEFAULT NULL` | Date of birth |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | **Note:** Missing trailing comma on line 60 of `gd_hms.sql` |

### `hostellers`
Contains basic hosteller directory information.

| Column | Type | Constraints |
|---|---|---|
| `hosteller_id` | `INT(11)` | `NOT NULL AUTO_INCREMENT`, `PRIMARY KEY` |
| `name` | `VARCHAR(100)` | `NOT NULL` |
| `birth_date` | `DATE` | `DEFAULT NULL` |
| `email` | `VARCHAR(100)` | `DEFAULT NULL` |
| `phone_number` | `VARCHAR(15)` | `DEFAULT NULL` |
| `room_number` | `INT(11)` | `DEFAULT NULL` |
| `hostel_name` | `VARCHAR(50)` | `DEFAULT NULL` |

### `attendance`
Stores daily attendance records for hostellers.

| Column | Type | Constraints |
|---|---|---|
| `id` | `INT(11)` | `NOT NULL AUTO_INCREMENT`, `PRIMARY KEY` |
| `username` | `VARCHAR(50)` | `NOT NULL`, `INDEX` |
| `date` | `DATE` | `NOT NULL` |
| `status` | `ENUM('P', 'A', 'L')` | `NOT NULL` (`P`=Present, `A`=Absent, `L`=Leave) |

### `outpass_requests`
Manages student outpass requests.

| Column | Type | Constraints |
|---|---|---|
| `request_id` | `INT(11)` | `NOT NULL AUTO_INCREMENT`, `PRIMARY KEY` |
| `user_id` | `INT(11)` | `DEFAULT NULL`, `INDEX` |
| `request_date` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` |
| `start_date` | `DATE` | `DEFAULT NULL` |
| `end_date` | `DATE` | `DEFAULT NULL` |
| `reason` | `TEXT` | `DEFAULT NULL` |
| `status` | `ENUM('Pending', 'Approved', 'Rejected')` | `DEFAULT 'Pending'` |
| `username` | `VARCHAR(50)` | `DEFAULT NULL` |

### `warden`
Contains login and contact details of wardens.

| Column | Type | Constraints |
|---|---|---|
| `warden_id` | `INT(11)` | `NOT NULL AUTO_INCREMENT`, `PRIMARY KEY` |
| `username` | `VARCHAR(50)` | `NOT NULL` |
| `password` | `VARCHAR(255)` | `NOT NULL` |
| `email` | `VARCHAR(100)` | `DEFAULT NULL` |
| `phone` | `VARCHAR(20)` | `DEFAULT NULL` |

---

## 3. Data Integrity Considerations

- **Known SQL Defect:** Line 60 of `services/database/gd_hms.sql` (`created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`) is missing a trailing comma before `PRIMARY KEY (user_id)`.
- Foreign key constraints are not explicitly declared; relationships are maintained by `username` and `user_id` indexes.
