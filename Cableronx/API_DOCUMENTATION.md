# API Reference — Cableronx

> **Notice:** Cableronx has **no custom backend API**. It is a static client-side product showcase for a **patent-applied** product. The only external HTTP API call in the codebase is the third-party Web3Forms submission in `src/components/ContactSection.jsx`.

---

## 1. External Integration: Web3Forms

- **Endpoint:** `https://api.web3forms.com/submit`
- **Method:** `POST`
- **Authentication:** `access_key` in JSON body (currently placeholder `YOUR_ACCESS_KEY_HERE` in `src/components/ContactSection.jsx`).

### Request Headers
```json
{
  "Content-Type": "application/json",
  "Accept": "application/json"
}
```

### Request Body Schema
```json
{
  "access_key": "YOUR_ACCESS_KEY_HERE",
  "name": "string (required)",
  "email": "string (required)",
  "message": "string (required)",
  "subject": "New Message from Cableronx: <name>"
}
```

### Response Handling (`ContactSection.jsx`)
- **Success (`result.success === true`):** Sets `submitted` to `true` and resets form fields.
- **API Error (`result.success === false`):** Sets `error` to `'Something went wrong. Please try again.'`.
- **Network Error (`catch`):** Sets `error` to `'Failed to connect. Please check your internet.'`.

---

## 2. Related Documentation

- [README.md](README.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [TECH_STACK.md](TECH_STACK.md)
