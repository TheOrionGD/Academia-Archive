# User Journey Documentation — Hostelvor

> **Related Documentation:** [README.md](README.md) · [PRD.md](PRD.md) · [DESIGN.md](DESIGN.md) · [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md)

---

## 1. User Roles and Permissions

| Role | Access |
|---|---|
| `hosteller` | View own profile, mark/update own attendance, submit/cancel own outpass requests |
| `warden` | View all attendance & summaries, approve/reject outpasses, view/filter hostellers, view birthday alerts |

---

## 2. Registration and Login Journey

```mermaid
flowchart TD
    A["Launch app/homepage.py"] --> B["Click Get Started Portal"]
    B --> C["Login Window (app/login.py)"]
    C -->|New Student| D["Click Register -> app/register.py"]
    D --> E["Fill 11 Fields + DOB -> Submit"]
    E --> C
    C -->|Existing User| F["Enter Username & Password -> Login"]
    F -->|Invalid| G["Error Dialog: Invalid credentials"]
    F -->|role = hosteller| H["Hosteller Dashboard"]
    F -->|role = warden| I["Warden Dashboard"]

    style A fill:#414A4C,stroke:#C9A227,color:#ffffff
    style H fill:#414A4C,stroke:#C0C0C0,color:#ffffff
    style I fill:#414A4C,stroke:#D4AF77,color:#ffffff
```

---

## 3. Role-Specific Workflows

### Hosteller Workflow (`app/hosteller_dashboard.py`)
1. **View Info:** Inspect personal, academic, and room details.
2. **Manage Attendance:** Select date and mark `P` (Present), `A` (Absent), or `L` (Leave).
3. **Request Outpass:** Enter start date, end date, and reason; submits as `Pending`.
4. **Outpass History:** Track approval status or cancel pending requests.

### Warden Workflow (`app/warden_dashboard.py`)
1. **View Attendance / Summary:** Inspect daily logs and aggregated attendance counts.
2. **Approve Outpass:** Review `Pending` requests and set status to `Approved` or `Rejected`.
3. **View / Filter Hostellers:** Browse or filter the student roster.
4. **Birthday Alerts:** View students celebrating a birthday on the current date.

---

## 4. Interactive Landing Simulator Journey (`landing/index.html`)

Evaluators can open `landing/index.html` in any browser and switch between **Try Student Panel** and **Try Warden Panel** to test simulated attendance, outpass, and roster workflows without a MySQL server.
