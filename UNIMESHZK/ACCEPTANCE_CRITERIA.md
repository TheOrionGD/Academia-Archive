# Acceptance Criteria - UNIMESHZK

Verification labels:
- **Source verified:** implementation exists and can be inspected.
- **Test configured:** test file exists.
- **Runtime verified:** manually confirmed in this repository work, not asserted unless evidence exists.

## AC-01 Backend startup

**Preconditions:** valid `DATABASE_URL`; production requires signing keys and Firebase service account.

- **Positive:** backend connects, initializes keys/Firebase, registers routes, and listens on `PORT` or `5000`.
- **Negative:** missing `DATABASE_URL` or invalid environment causes startup failure.
- **Edge:** invalid port value is rejected by Zod.
- **Status:** source verified; runtime unverified.

## AC-02 Health endpoint

- `GET /health` returns success and database state.
- Database ready state is reflected as `connected` or `disconnected`.
- **Status:** source verified; runtime unverified.

## AC-03 Device registration

**Precondition:** Firebase bearer token.

- Fingerprint must contain exactly 64 characters.
- `publicKey` must be non-empty.
- Invalid body returns `400 VALIDATION_ERROR`.
- Missing/invalid Firebase token returns `401`.
- **Status:** source and test-file coverage exist; runtime unverified.

## AC-04 Device challenge

- Challenge requires device-session JWT.
- Challenge endpoint allows 5 requests per minute.
- Challenge is 60 seconds and single-use.
- Invalid or mismatched signature is rejected.
- **Status:** source/test coverage exists; runtime unverified.

## AC-05 Episode creation

- Category, urgency, coordinates, and required SHARP fields pass Zod validation.
- Latitude/longitude cannot both be zero.
- Radius is integer 50-50000.
- Episode is associated with JWT device ID.
- Invalid input returns `400`.
- **Status:** source/test coverage exists; runtime unverified.

## AC-06 Nearby episode discovery

- Valid JWT and latitude/longitude/radius are required.
- Results are constrained by source implementation and radius.
- Invalid latitude, longitude, or radius is rejected.
- **Status:** source verified; runtime unverified.

## AC-07 Episode cancellation

- Only the requester device may cancel the owned episode.
- Unknown/non-owner/cancelled states return controller-specific errors.
- **Status:** source verified; runtime unverified.

## AC-08 Capsule issue/redeem/revoke

- Issue requires episode ID, helper ID, QR token, and blinded grid cell.
- Redeem requires a valid, unexpired, unredeemed capsule token.
- Revoke changes active capsule state.
- Invalid capsule state returns `INVALID_OR_USED`.
- **Status:** source/test coverage exists; runtime unverified.

## AC-09 Outcome

- Requires episode ID, category, result, and completion-window boolean.
- Risk level is integer 1-5 if supplied.
- Episode state and outcome controller rules must accept the operation.
- **Status:** source/test coverage exists; runtime unverified.

## AC-10 Profile

- Upsert requires first and last names.
- Upgrade requires first name, last name, phone, and mandatory guardian fields.
- Profile fetch/update is associated with JWT device ID.
- **Status:** source/test coverage exists; runtime unverified.

## AC-11 Location watchdog

- Location ping validates coordinate range.
- Device-location record stores active session and last ping.
- Manual scan or interval triggers guardian notification logic.
- FCM and Brevo delivery require credentials and external verification.
- **Status:** source/test coverage exists; runtime unverified.

## AC-12 WebRTC ICE

- JWT bearer token is required.
- STUN servers are returned.
- TURN entries require `TURN_URLS` and secret or username/password configuration.
- **Status:** source/test coverage exists; network behavior unverified.

## AC-13 Email OTP

- Valid email required.
- 7-digit code expires after 10 minutes.
- Wrong or expired OTP is rejected.
- Development may include `devOtp`.
- OTP state is process-memory only.
- **Status:** source verified; email/runtime unverified.

## AC-14 Mobile navigation

- Splash, Welcome, tabs, and stack routes render.
- Bottom tab insets adapt to safe-area bottom values.
- Light/dark theme store works.
- Native permissions denied do not crash the app.
- **Status:** source/test configured; runtime unverified.

## AC-15 Mobile tests

Repository includes Jest tests for API, stores, components, SHARP, QR, keychain, calls, and emergency UI. Passing status is not claimed until a test run is completed.

## AC-16 Admin routes

- Valid session JWT is required.
- Paginated data routes return success/pagination shapes.
- Simulation and wipe routes must not be exposed as public production endpoints.
- Separate admin role authorization is **not implemented**.
- **Status:** source verified; authorization gap documented.
