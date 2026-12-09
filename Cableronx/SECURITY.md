# Security Policy — Cableronx

## Scope
**Cableronx** is a static client-side React 19 + Vite 8 product showcase for a **patent-applied** product. It has no backend server, database, or user authentication.

## Implemented Controls & Known Limitations
- **Client-Side Only:** No server-side secrets or database credentials are stored in this repository.
- **Contact Form (`ContactSection.jsx`):** Uses Web3Forms (`https://api.web3forms.com/submit`) with a placeholder `YOUR_ACCESS_KEY_HERE`. Do not commit private keys or sensitive credentials.

## Reporting a Vulnerability
If you discover a security issue in this repository, please report it responsibly by emailing `cableronx@gmail.com` rather than opening a public issue.
