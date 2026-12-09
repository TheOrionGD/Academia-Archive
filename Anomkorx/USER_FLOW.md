# User Journey Documentation — Anomkorx

> **Related Documentation:** [README](README.md) · [Design](DESIGN.md) · [API Documentation](API_DOCUMENTATION.md)

---

## 1. User Roles and Permissions

| Role | Access Level |
|---|---|
| **Analyst** (`allow_analyst`) | Full access to `/anomalies`, `/infer`, `/infer/batch`, `/model/status`, `/incidents`, and all SOC dashboard views |
| **Standard User** | Access to `/health`, `/users/me`, and basic authenticated views |

---

## 2. Registration and Login Journey

1. User opens `/register` (`Register.jsx`) or `/login` (`Login.jsx`).
2. Submitting credentials calls `POST /users/` or `POST /token`.
3. On success, the JWT token is stored in client state and `ProtectedRoute.jsx` grants access to the SOC dashboard.

---

## 3. Main Navigation & SOC Triage Flow

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#414A4C', 'primaryTextColor': '#E5E4E2', 'primaryBorderColor': '#D4AF77', 'lineColor': '#C0C0C0'}}}%%
flowchart LR
    A["Login (Login.jsx)"] --> B["Dashboard (Dashboard.jsx)"]
    B --> C["Live WS Stream (/ws/analyze)"]
    B --> D["Alerts View (AlertsPage.jsx)"]
    B --> E["Incidents View (IncidentsPage.jsx)"]
    D --> E
```

---

## 4. Error & Session Handling

- **Unauthorized (`401`/`403`):** `ProtectedRoute.jsx` redirects unauthenticated users to `Login.jsx`; API returns HTTP 401/403 for invalid or insufficient-role tokens.
- **Logout:** Clears the stored JWT token from client state and terminates the active WebSocket connection.
