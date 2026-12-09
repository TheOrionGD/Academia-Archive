# Acceptance Criteria

Verification status values:

- **Source verified:** implementation was found in code.
- **Build verified:** compilation or command execution succeeded.
- **Operationally unverified:** host/browser/provider behavior was not executed.
- **Not implemented:** no implementation was found.

## AC-01: Welcome and Onboarding

**Description:** Launch the application and complete the onboarding flow.

**Preconditions:** A graphical desktop and a compatible JDK.

**Expected behavior:** The welcome screen appears, **Get Started** opens onboarding, and the four steps move forward/back correctly.

**Positive scenarios**
- Start the app and view project identity.
- Continue through all onboarding steps.
- Open the dashboard from the final step.

**Negative scenarios**
- Use Back on the first step: no earlier step is expected.
- Use Next on the final step: dashboard is expected.

**Status:** Source verified; GUI runtime not automated.

## AC-02: IPv4 and IPv6 Validation

**Description:** Reject invalid address input and accept valid IPv4/IPv6 syntax.

**Preconditions:** IP input screen is open.

**Positive input conditions**
- `203.0.113.10`
- `2001:db8::1`

**Negative input conditions**
- Empty text
- `999.999.999.999`
- `example.com`
- Invalid IPv6 syntax

**Expected output**
- Valid input starts metadata lookup.
- Invalid input shows "Invalid IPv4 or IPv6 address."

**Status:** Source verified.

## AC-03: Public IP Metadata Lookup

**Description:** Retrieve and display public metadata.

**Preconditions:** Internet access and ipwho.is availability.

**Expected output**
- Successful provider lookup opens the metadata report.
- `success=false` or HTTP failure shows a clear status.
- Lookup controls are re-enabled after completion.

**Edge cases**
- Public egress lookup may contain a router, VPN, or carrier address.
- Provider fields missing from a response are omitted.

**Status:** Implemented; live provider behavior operationally unverified.

## AC-04: Local Interface Detection

**Description:** Display active local non-loopback interface addresses.

**Preconditions:** At least one active network interface.

**Expected behavior**
- No HTTP provider request is sent.
- Loopback and multicast addresses are excluded.
- IPv4 and IPv6 values are labelled by interface.

**Negative scenarios**
- No active interface: clear failure status.
- Enumerating interfaces fails: clear error status.

**Status:** Source verified.

## AC-05: Result Export

**Description:** Export the active result or copy a summary.

**Preconditions:** A metadata or local-interface result exists.

**Positive scenarios**
- PNG creates an image from the JTable.
- CSV creates `Attribute,Value` rows.
- JSON writes each current map entry.
- Copy Summary uses the system clipboard.

**Negative scenarios**
- Save dialog cancelled: no export action.
- File write fails: error dialog appears.

**Status:** Source verified.

## AC-06: Session Lookup History

**Description:** Retain up to 25 public lookup entries for the running process.

**Preconditions:** One or more public lookups complete.

**Expected behavior**
- History is newest-first.
- Selecting and opening a row restores its report.
- Clearing history empties the table and list.
- Closing the app discards history.

**Edge case:** A 26th entry removes the oldest entry.

**Status:** Source verified.

## AC-07: Loopback Map

**Description:** Open Leaflet/OpenStreetMap in the default browser.

**Preconditions:** Desktop browser support and internet access.

**Positive scenarios**
- `/map` returns HTML.
- User may select a map point.
- The browser location permission flow is triggered only after clicking **Locate me**.

**Negative scenarios**
- Browser unavailable: status and dialog describe failure.
- Host is not loopback exact value: `/map` and `/location` return 404.

**Status:** Source and validation verified; browser runtime operationally unverified.

## AC-08: Location Payload Security

**Description:** Accept only a valid local, token-bound location.

**Preconditions:** Map bridge is running.

**Positive scenario**
- JSON body has exact loopback Origin/Host, matching token, and valid coordinates.

**Negative scenarios**
- Wrong Origin: 403.
- Wrong Host: 404.
- Wrong method: 404.
- Wrong token: 400.
- Invalid coordinates: 400.
- Body over 4096 characters: 413.
- Accuracy negative or non-finite: 400.

**Status:** Source verified.

## AC-09: Privacy and Scope

**Description:** Prevent claims or actions of covert tracking.

**Expected behavior**
- Local interface detection stays local.
- Browser location requires explicit browser/user action.
- No account, database, or unknown-device discovery exists.

**Status:** Source verified.

## AC-10: Compilation

**Description:** Compile the desktop application.

**Command**

```bash
javac -d src/bin src/MobileTrackingSystem.java
```

**Expected output:** Exit code 0.

**Status:** Build verified in the repository environment.
