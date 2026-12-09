# Acceptance Criteria — Worldekov Ecosphere

## Status vocabulary

- **Implemented in source:** Related logic exists; no runtime claim.
- **Partially implemented:** A subset of the expected flow exists.
- **Not met:** Source evidence conflicts with the expected behavior.
- **Not verified:** No suitable test or runtime evidence was found.
- **Planned:** Requirement has no current implementation evidence.

The criteria below are product checks, not a test report. Automated test files were not found in the current frontend, Java, or Python source trees.

## AC-01 — Local startup

**Description:** A developer can install and run each service using documented runtimes.

**Preconditions:** Node/npm, Java 17, Python 3.11, and per-service environment are available.

**Expected behaviour:** Client, Spring gateway, and FastAPI start independently; health endpoints respond; missing optional services are reported clearly.

**Positive scenario:** Start each service with valid local configuration and call the documented health endpoint.

**Negative/edge scenarios:** Missing dependencies, unavailable MongoDB, invalid environment, unavailable ML service.

**Status:** **Not verified.** Python dependencies imported by code are not fully declared; no full startup test is present.

## AC-02 — Authentication

**Description:** Login and registration authenticate users and produce a valid session.

**Preconditions:** A supported identity provider and test account exist.

**Expected behaviour:** Invalid credentials are rejected; successful credentials yield a signed, expiring token; logout invalidates or revokes the session.

**Negative scenarios:** Wrong password, unknown user, expired token, missing token, role tampering, replayed OTP.

**Status:** **Not met.** Current login code does not verify the submitted password; secure token/session lifecycle is not established.

## AC-03 — Role and tenant authorization

**Description:** API access is checked on the server for role and tenant scope.

**Preconditions:** Authenticated test identities for each role and tenant.

**Expected behaviour:** Allowed operations succeed; cross-role and cross-tenant access is rejected without disclosing protected data.

**Edge scenarios:** Missing tenant claim, forged role, stale membership, malformed token.

**Status:** **Not verified / partially implemented.** Spring security configuration and selective method-level checks exist; Next middleware excludes `/api`.

## AC-04 — MongoDB-backed persistence

**Description:** Supported writes persist and reads return the correct scoped record.

**Preconditions:** Isolated test MongoDB and known fixture data.

**Expected behaviour:** Create/read/update operations preserve required fields and tenant ownership.

**Negative scenarios:** Database unavailable, duplicate indexed email, malformed document, partial write.

**Status:** **Partially implemented; not verified.** Mongo client/repositories exist, but there are no database integration tests or migration framework.

## AC-05 — Safe database seeding

**Description:** Seed operations cannot silently destroy non-test data.

**Preconditions:** Seed route enabled only in a disposable development/test environment.

**Expected behaviour:** Production execution is denied; test seed is explicit and has documented reset behavior.

**Negative scenario:** Request seed without reset permission or from a production environment.

**Status:** **Not met.** The Next.js seed route resets collections by default and exposes GET and POST handlers.

## AC-06 — Forecast endpoint

**Description:** Forecast accepts valid historical activity and returns a forecast response.

**Preconditions:** FastAPI service, declared numerical dependencies, at least seven valid history records.

**Expected behaviour:** Response status is success with forecast points; short history yields `insufficient_data`.

**Negative/edge scenarios:** Empty history, malformed timestamp, missing metrics, model runtime failure.

**Status:** **Implemented in source; not verified.** The handler trains an XGBoost regressor and predicts 30 days; accuracy is not established.

## AC-07 — Anomaly endpoint

**Description:** Anomaly analysis returns per-record anomaly results for sufficient history.

**Preconditions:** FastAPI service and at least seven valid records.

**Expected behaviour:** Response includes status and anomaly entries; short history yields `insufficient_data`.

**Negative/edge scenarios:** Constant features, missing values, scikit-learn unavailable.

**Status:** **Implemented in source; not verified.** Isolation Forest and a statistical fallback are present.

## AC-08 — Optimization endpoint

**Description:** Candidate actions are ranked subject to the supplied action limit and weights.

**Preconditions:** FastAPI service and valid candidate payload.

**Expected behaviour:** Feasible solutions return selected action records; empty candidates can return an empty list.

**Negative/edge scenarios:** Missing solver, negative/zero limits, invalid weights, no feasible solution.

**Status:** **Implemented in source; not verified.** OR-Tools/SCIP code exists; optimization assumptions and operational value are not validated.

## AC-09 — OCR and AI classification

**Description:** Image/text workflows return provenance and distinguish real provider output from fallback.

**Preconditions:** Supported image or text; Tesseract/provider configured where applicable.

**Expected behaviour:** Extracted/classified result includes method/source; provider or OCR failure is visible.

**Negative scenarios:** Invalid image, unsupported MIME type, missing Tesseract, missing provider key.

**Status:** **Partially implemented / not met for provenance.** OCR code includes a synthetic fallback response; fallback content must not be represented as extracted text.

## AC-10 — API contract documentation

**Description:** Documented routes and payloads match current source.

**Preconditions:** API route definitions and DTOs reviewed.

**Expected behaviour:** Methods, paths, auth, request/response fields, and error behavior match code.

**Status:** **Documentation in progress; not contract-tested.** See [API_DOCUMENTATION.md](API_DOCUMENTATION.md).

## AC-11 — Accessibility and responsive layout

**Description:** Representative routes work with keyboard, zoom, screen readers, reduced motion, and supported viewport sizes.

**Expected behaviour:** Focus is visible, controls are named, content reflows, and contrast meets project targets.

**Status:** **Not verified.** A contrast-audit script and responsive utility classes exist; comprehensive test evidence does not.

## AC-12 — Build, test, and deployment

**Description:** Active client and service components build and deploy through documented automation.

**Expected behaviour:** CI runs lint/tests/build for active source and publishes only successful artifacts.

**Status:** **Not verified / partially configured.** A GitHub Pages workflow targets absent `WorldekovReactClient/`; no test files were found.

Related requirements: [PRD.md](PRD.md). Follow-up work: [TASK.md](TASK.md).
