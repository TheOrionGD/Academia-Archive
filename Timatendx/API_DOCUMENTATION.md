# API Documentation

## 1. API overview

The application uses Java Servlets and JSON; it has no REST framework or API version.

Assumed deployed context:

```text
/attendance-management-system-1.0.0
```

This is derived from the Maven artifact ID and frontend calls in [app.js](src/main/webapp/js/app.js). Another context requires updating frontend URLs.

## 2. Security

- Authentication: Not implemented.
- Authorization: Not implemented.
- API keys: Not implemented.
- Rate limiting: Not implemented.
- CORS: Not configured.

See [SECURITY.md](SECURITY.md).

## 3. Endpoint inventory

Mappings are from [web.xml](src/main/webapp/WEB-INF/web.xml).

| Method | Path | Servlet |
|---|---|---|
| GET | `/students` | `StudentServlet` |
| POST | `/students` | `StudentServlet` |
| GET | `/attendance` | `AttendanceServlet` |
| POST | `/attendance` | `AttendanceServlet` |
| GET | `/view-attendance` | `ViewAttendanceServlet` |
| GET | `/api/*` | `ApiRootServlet` |

## 4. `GET /students`

**Response: `200 OK`**

```json
[
  {
    "id": 33,
    "name": "GODFREY T R"
  }
]
```

The name is repository seed data and is only one response example.

**Error: `500 Internal Server Error`**

```json
{
  "error": "Unable to load students."
}
```

## 5. `POST /students`

**Request**

```json
{
  "name": "Student Name"
}
```

**Rules**

- Name must be non-null and non-blank.
- The servlet trims the name.

**Responses**

- `200`: `{"message":"Student added successfully."}`
- `400`: `{"error":"Invalid student name."}`
- `400`: `{"error":"Malformed JSON payload."}`
- `500`: `{"error":"Unable to add student."}`

No UI currently calls this endpoint.

## 6. `POST /attendance`

**Request**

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

**Rules**

- Date must be non-null and non-empty.
- Date must parse with `java.sql.Date.valueOf`.
- Null status defaults to `Absent`.
- No separate servlet check validates status against Present/Absent; the MySQL ENUM provides database-level validation.

**Responses**

- `200`: `{"message":"Attendance submitted successfully."}`
- `400`: `{"message":"Invalid attendance payload."}`
- `400`: `{"message":"Malformed JSON payload."}`
- `500`: `{"message":"Unable to save attendance."}`

## 7. `GET /attendance`

**Response: `200 OK`**

```json
{
  "message": "Attendance endpoint. Use POST to submit attendance."
}
```

## 8. `GET /view-attendance`

**Query parameter**

| Name | Required | Format | Behaviour |
|---|---|---|---|
| `date` | No | `YYYY-MM-DD` | Filters records |

**Response: `200 OK`**

```json
[
  {
    "id": 1,
    "studentId": 33,
    "studentName": "GODFREY T R",
    "date": "2026-04-06",
    "status": "Present"
  }
]
```

**Error: `500 Internal Server Error`**

```json
{
  "message": "Unable to load attendance records."
}
```

## 9. `GET /api/*`

For the root path, the implementation returns:

```json
{
  "endpoints": [
    "/api/students",
    "/api/attendance",
    "/api/view-attendance"
  ]
}
```

Other `/api/*` paths return 404.

**Known mismatch:** `/api/students`, `/api/attendance`, and `/api/view-attendance` are advertised but are not mapped in [web.xml](src/main/webapp/WEB-INF/web.xml).

## 10. API response notes

- Gson serializes bodies.
- No pagination or sorting parameters are supported.
- No content negotiation is implemented.
- No external integration or webhook is present.
