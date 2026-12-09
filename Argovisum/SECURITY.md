# Security Policy — Argovisum

## Implemented Security Mechanisms

- **Password Hashing**: `server/routes/auth.js` hashes passwords using `bcryptjs` with `bcrypt.genSalt(10)`.
- **JWT Authentication**: `server/middleware/auth.js` verifies `Authorization: Bearer <token>` headers using `process.env.JWT_SECRET` (30-day expiration).
- **Protected Routes**: `/api/user/*` and `POST /api/quizzes/submit` require valid JWTs.

## Known Security Limitations

- `server/server.js` uses permissive `cors()` without origin restrictions.
- No rate-limiting middleware is configured on authentication or API endpoints.
- `GET /api/auth/google` and `GET /api/auth/github` are unimplemented skeleton routes.
- `server/server.js` references `dotenv.config({ path: './Android' })` (file deleted in commit `bf7bded`).

## Reporting a Vulnerability

No dedicated security contact email has been established in this repository. Please report security issues via GitHub Issues or Pull Requests on [`https://github.com/TheOrionGD/Argovisum`](https://github.com/TheOrionGD/Argovisum) without disclosing exploitable secrets publicly.
