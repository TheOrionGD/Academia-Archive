# User Flow

## 1. Roles and Permissions

The application has one desktop user role. No registration or authorization exists.

## 2. Registration and Login

No registration or login workflow is implemented.

## 3. Onboarding

```mermaid
flowchart TD
  Start[Launch application] --> Welcome[Welcome screen]
  Welcome --> Begin[Press Get Started]
  Begin --> S1[Step 1: Identify IP]
  S1 --> S2[Step 2: How to obtain IP]
  S2 --> S3[Step 3: Paste IP]
  S3 --> S4[Step 4: Completion and export]
  S4 --> Dashboard[Main dashboard]
```

The Back button can move to a previous onboarding step. Next on the final step opens the dashboard.

## 4. Main Navigation

```mermaid
flowchart LR
  Dashboard --> IP[IP Address Geolocation]
  Dashboard --> Map[Live Location Map]
  Dashboard --> History[Lookup History]
  IP --> Input[IP input workflow]
  Map --> Browser[Browser Leaflet workflow]
  History --> Report[Selected lookup report]
```

## 5. Public IP Metadata Journey

```mermaid
sequenceDiagram
  actor User
  participant UI
  participant Worker
  participant ipwho.is

  User->>UI: Enter IP and retrieve
  UI->>UI: Validate IPv4/IPv6
  alt Invalid IP
    UI-->>User: Invalid address status
  else Valid IP
    UI->>Worker: Start lookup
    Worker->>ipwho.is: GET metadata
    alt HTTP/provider failure
      ipwho.is-->>Worker: Error
      Worker-->>UI: Failure message
      UI-->>User: Retry with status
    else Success
      ipwho.is-->>Worker: JSON
      Worker-->>UI: Map data
      UI-->>User: Metadata table
    end
  end
```

## 6. Public Egress IP Journey

The user presses **Fetch My Public IP**. The app calls ipwho.is without an IP path and displays the provider-returned address and metadata.

This address may represent a router, VPN, or carrier gateway rather than a directly unique device.

## 7. Local Interface Journey

1. Press **Detect This Device's IPs**.
2. SwingWorker enumerates active interfaces.
3. Loopback and multicast addresses are excluded.
4. The app groups IPv4/IPv6 values by interface.
5. A local metadata table is displayed.

No ipwho.is lookup occurs for this action.

## 8. Export Journey

From the metadata result screen:

- **Export as PNG** opens a save dialog and paints the JTable.
- **Export as CSV** writes `Attribute,Value`.
- **Export as JSON** writes the current result map.
- **Copy Summary** writes a formatted summary to the system clipboard.

If saving or exporting fails, a dialog reports the exception message.

## 9. Live Map and Location Journey

```mermaid
flowchart TD
  Open[Open Live Location Map] --> Bridge[Start loopback server]
  Bridge --> Browser[Open default browser]
  Browser --> Choice{Choose action}
  Choice -->|Locate me| Permission[Browser asks geolocation permission]
  Permission -->|Allowed| GPS[Browser supplies coordinates]
  Permission -->|Denied| Denied[Show location unavailable]
  Choice -->|Click map| Point[Select manual map point]
  GPS --> Share[Share with desktop app]
  Point --> Share
  Share --> Validate[Validate loopback payload]
  Validate --> Accepted[Display coordinates in Swing]
  Validate -->|Invalid| Reject[Return HTTP 400]
```

## 10. History Journey

1. Open Lookup History.
2. Select one row.
3. Press **Open Selected** to display the stored report.
4. Alternatively press **Clear History**.

History is newest-first and limited to 25 entries for this process only.

## 11. Session and Logout

There is no login session or logout action. Closing the application stops the loopback server and discards in-memory history.

## 12. Error and Exception Paths

- Invalid IP address: inline red status.
- Provider HTTP failure: inline failure status.
- Provider success false: provider message or generic failure.
- Browser unsupported: dialog and status text.
- Local location denied: browser status text.
- Invalid location payload: HTTP 400.
- Export failure: error dialog.
