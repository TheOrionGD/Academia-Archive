# Acceptance Criteria

## Verification status

No automated test suite exists. Criteria are source-derived specifications and are not runtime-verified. See [TASK.md](TASK.md).

## AC-01: Load roster

**Preconditions:** MySQL is initialized and `students` has rows.

**Expected behavior:** `GET /students` returns JSON ordered by name.

**Negative tests:** SQL failure returns HTTP 500; empty table returns empty array.

**Status:** Implemented; runtime-unverified.

## AC-02: Add student

**Preconditions:** Database is reachable.

**Expected behavior:** Valid non-blank name creates a student and returns success JSON.

**Negative tests:** Blank name or malformed JSON returns HTTP 400; SQL failure returns HTTP 500.

**Status:** Implemented endpoint; no UI; runtime-unverified.

## AC-03: Mark individual status

**Preconditions:** Student cards are loaded.

**Expected behavior:** Selecting Present or Absent updates that student and card state.

**Status:** Implemented; browser-unverified.

## AC-04: Mark all present

**Preconditions:** At least one student is loaded.

**Expected behavior:** Every student status becomes Present and a success alert appears.

**Status:** Implemented; browser-unverified.

## AC-05: Submit attendance

**Input**

```json
{
  "date": "2026-04-06",
  "records": [
    {"studentId": 33, "status": "Present"}
  ]
}
```

**Expected behavior:** Existing rows for the date are deleted, submitted rows are batch inserted, and the transaction commits.

**Negative tests:** Missing date returns HTTP 400; malformed JSON returns HTTP 400; SQL failure returns HTTP 500.

**Edge case:** Re-submission replaces that date instead of duplicating rows.

**Status:** Implemented; explicit rollback and runtime behavior are unverified.

## AC-06: View all records

**Expected behavior:** `GET /view-attendance` returns records ordered by date descending and name ascending.

**Negative tests:** SQL failure returns HTTP 500; no records returns empty array.

**Status:** Implemented; runtime-unverified.

## AC-07: Filter records by date

**Input:** `GET /view-attendance?date=2026-04-06`

**Expected behavior:** Only selected-date rows are returned.

**Status:** Implemented; runtime-unverified.

## AC-08: Clear date filter

**Expected behavior:** Date state clears and `/view-attendance` loads all records.

**Status:** Implemented; browser-unverified.

## AC-09: Authentication and authorization

**Expected behavior:** No role or permission behavior exists in this implementation.

**Status:** Not implemented.

## AC-10: Responsive UI

**Preconditions:** Browser width is below 860px.

**Expected behavior:** Operational layouts narrow or wrap and student cards remain usable.

**Status:** Source implemented; visual verification not performed.

## AC-11: Maven package

**Preconditions:** Java 21 and Maven are available.

**Expected behavior:** `mvn clean package` creates `target/attendance-management-system-1.0.0.war`.

**Status:** Configured; build not executed for this documentation.
