# UI/UX Design Documentation — Hostelvor

> **Related Documentation:** [README.md](README.md) · [PRD.md](PRD.md) · [USER_FLOW.md](USER_FLOW.md)

---

## 1. Design Philosophy and Principles

Hostelvor's interface is designed around **clarity, role separation, and low-friction navigation**:
- **Desktop (`app/`):** Clean, card-based Tkinter layouts with consistent padding, centered windows, and clear emoji-prefixed action labels.
- **Landing Showcase (`landing/`):** Modern dark-mode presentation with glassmorphic cards and interactive tabs to mirror the desktop experience in a browser.

---

## 2. Colour Palette and Typography

### Desktop Theme (`app/gui_helper.py`)
| Token | Hex | Usage |
|---|---|---|
| `bg` | `#f1f5f9` | Window background (Slate 100) |
| `card` | `#ffffff` | Card/panel background |
| `text` | `#1e293b` | Primary text (Slate 800) |
| `text_muted` | `#64748b` | Secondary text (Slate 500) |
| `primary` | `#4f46e5` | Primary actions (Indigo 600) |
| `success` | `#10b981` | Confirmations/approvals (Emerald 500) |
| `danger` | `#ef4444` | Errors/rejections (Rose 500) |
| `warning` | `#f59e0b` | Warnings/alerts (Amber 500) |

- **Typography:** `Segoe UI` (sizes 8–18pt, regular and bold).
- **Login Theme Toggle (`app/login.py`):** Supports switching between Light (`#eafaf1` / `#2c3e50`) and Dark (`#0f2027` / `#7fffd4`).

### Documentation & Brand Palette
- Gold `#C9A227`, Silver `#C0C0C0`, Warm Gold `#D4AF77`, Charcoal `#414A4C`.

---

## 3. Spacing, Sizing, and Layout System

- Windows are centered on screen using `center_window(root, width, height)` in `app/gui_helper.py`:
  - `homepage.py`: `750x500`
  - `login.py`: `420x420`
  - `register.py`: `480x520`
- Buttons use `padx=15`, `pady=6`, `relief="flat"`, `bd=0`, and `cursor="hand2"`.

---

## 4. Component Design and Reusable Patterns

`app/gui_helper.py` provides shared styling helpers:
- `apply_button_style(btn, bg_color, fg_color, hover_bg)` — binds `<Enter>` and `<Leave>` hover states.
- `apply_label_style(lbl, font_size, bold, color)` — applies consistent font and inherited background.
- `style_entry(entry)` — applies 1px border highlight (`#cbd5e1`, focus `#4f46e5`).

---

## 5. Navigation and Page Layouts

- **Desktop:** `homepage.py` features a top navbar (`Home`, `Features`, `Copyright`), hero section, and a 2x2 capabilities grid. Dashboards open dedicated sub-windows/frames for each action.
- **Landing Showcase:** `landing/index.html` features a sticky navbar (`About System`, `Database Schema`, `Interactive Simulator`) and tabbed Student/Warden panels.

---

## 6. Responsive Design Behaviour

- **Desktop (`app/`):** Fixed-size centered windows; not dynamically resizable for mobile viewports.
- **Landing Showcase (`landing/`):** Responsive CSS Grid and Flexbox layouts (`style.css`) adapting to desktop and smaller viewports.

---

## 7. Interaction Patterns and Animations

- **Desktop:** Hover color transitions on buttons and navbar links; modal `messagebox` feedback for confirmations and errors.
- **Landing Showcase:** Smooth scrolling, tab switching between Student and Warden panels, and live DOM updates in `landing/app.js`.

---

## 8. Accessibility Considerations

- High-contrast text colors (`#1e293b` on `#f1f5f9` / `#ffffff`).
- Masked password entry (`show="*"`) in `login.py` and `register.py`.
- **Limitation:** No screen-reader ARIA attributes or keyboard-only focus-trap testing has been performed on the Tkinter UI.

---

## 9. Existing Screenshots and Design References

- [landing/assets/hero.png](landing/assets/hero.png) — Hero dashboard illustration.
- [landing/assets/LOGO .png](landing/assets/LOGO%20.png) — Application logo/favicon.

---

## 10. Known UI/UX Limitations

- Tkinter windows use fixed dimensions rather than responsive scaling.
- `login.py` uses its own `theme_colors` dictionary separate from `gui_helper.THEME`.
