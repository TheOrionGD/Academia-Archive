## Summary

<!-- Describe what changed and why. -->

## Related Issue

<!-- Fixes #123 -->

## Supply Chain & Security Checklist

- [ ] Commits are signed (GPG / SSH / Sigstore) with verified identity.
- [ ] Dependency lockfiles updated deterministically (no unpinned dependencies added).
- [ ] No secrets, API keys, private keys, or certificates committed.
- [ ] SAST, secret scanning, license scanning, and dependency vulnerability checks pass.
- [ ] Any Critical/High vulnerability exception is documented with expiration in `security/exceptions.yaml`.
- [ ] Electron security boundaries preserved (`contextIsolation: true`, `nodeIntegration: false`, restricted `preload`).
- [ ] Tests added/updated and passing locally.
- [ ] Documentation updated if behavior, deployment, or security posture changed.

## Verification Evidence

```text
Paste relevant command output here.
```
