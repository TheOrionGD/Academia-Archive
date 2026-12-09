# User Journey Documentation — Cableronx

> **Notice:** This document describes the visitor journey on the **Cableronx** product showcase website (a **patent-applied** product showcase, not an established commercial product).

---

## 1. User Roles and Permissions

- **Public Visitor:** Unauthenticated access to all showcase sections, demo video, and contact form. No login, registration, or role-based access control exists.

---

## 2. Main Navigation & Showcase Flow

```mermaid
flowchart TD
    A["Land on HeroSection"] --> B["Scroll or Click Navbar Anchor"]
    B --> C["ProblemSection & SolutionSection"]
    C --> D["DemoSection (Watch Video)"]
    D --> E["Features, Benefits & Specs"]
    E --> F["FAQSection"]
    F --> G["ContactSection (Submit Form) or CTASection"]
```

---

## 3. Contact Form Submission Flow (`ContactSection.jsx`)

1. Visitor enters `name`, `email`, and `message`.
2. Visitor submits the form; `handleSubmit` checks that all three fields are non-empty.
3. `isSubmitting` is set to `true` and a `POST` request is sent to `https://api.web3forms.com/submit`.
4. On success, `submitted` becomes `true` and the form clears. On failure, an error message is displayed.

---

## 4. Related Documentation

- [README.md](README.md)
- [PRD.md](PRD.md)
- [DESIGN.md](DESIGN.md)
- [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md)
