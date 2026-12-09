# Contributing to Anomkorx

> **Related Documentation:** [README](README.md) · [Code of Conduct](CODE_OF_CONDUCT.md) · [Task Tracking](TASK.md)

Thank you for your interest in contributing to **Anomkorx**!

## 1. Prerequisites

- **Python 3.10+** and `pip` (`back-end/requirements.txt`)
- **Node.js 18+** and `npm` (`front-end/package.json`)
- **Docker & Docker Compose** (`docker-compose.yml`)
- **VMware + Ubuntu (Linux):** Recommended if working on Snort 3 (`scripts/build_snort3.sh`) or `scapy` packet capture, as Windows Firewall denies raw network interface access.

## 2. Development Setup

```bash
git clone https://github.com/TheOrionGD/Anomkorx.git
cd Anomkorx
cp .env.example .env
```

## 3. Verification Before Submitting a Pull Request

- **Backend RBAC tests:**
  ```bash
  cd back-end
  python test_rbac.py
  python verify_rbac.py
  ```
- **Frontend lint & build:**
  ```bash
  cd front-end
  npm run lint
  npm run build
  ```

## 4. Pull Request Guidelines

- Keep changes focused and update relevant documentation (`README.md`, `API_DOCUMENTATION.md`, `DATABASE_SCHEMA.md`) if endpoints or schemas change.
- Never commit `.env` files, real credentials, or secrets.
