# Contributing

## 1. Prerequisites

- Git
- A JDK that supports Java Swing/AWT and `com.sun.net.httpserver`
- A desktop graphical environment for GUI verification
- Internet access for external integration verification

No package manager or Java framework is configured in the repository.

## 2. Development Setup

```bash
git clone https://github.com/TheOrionGD/Mobitraxv.git
cd Mobitraxv
javac -d src/bin src/MobileTrackingSystem.java
java -cp src/bin MobileTrackingSystem
```

The repository does not provide an IDE project file or build wrapper.

## 3. Repository Workflow

1. Check repository status before starting.
2. Create a focused branch.
3. Make a surgical source or documentation change.
4. Compile the Java source.
5. Perform the smallest relevant runtime verification.
6. Update related documentation so implementations and status remain consistent.
7. Submit a pull request with evidence.

No branch naming convention is formally defined. A descriptive convention such as `feature/<name>` or `fix/<name>` is reasonable but is not currently repository policy.

## 4. Coding Standards

- Preserve the existing Java naming and Swing style.
- Use ASCII for new source text unless the existing file already uses required Unicode characters.
- Keep UI updates on the Swing event-dispatch thread.
- Keep network work out of UI event handlers through `SwingWorker` or a separate async mechanism.
- Validate external request values and content types.
- Do not add secrets or API keys.
- Do not claim IP geolocation is exact or supports covert tracking.

## 5. Commit Messages

No repository convention is configured. Use concise imperative summaries, for example:

```text
Add IPv6 validation test coverage
Fix loopback Host validation
Update architecture documentation
```

## 6. Issue Reporting

An issue should include:

- Environment and JDK version.
- Operating system.
- Exact steps to reproduce.
- Expected behavior.
- Actual behavior.
- Relevant logs or screenshots.
- Whether the issue involves ipwho.is, the browser, or local interface detection.

Do not include IP addresses, coordinates, cookies, tokens, or other private data in public reports.

## 7. Feature Proposals

Feature proposals should explain:

- User problem.
- Proposed behavior.
- Scope.
- Privacy implications.
- External dependencies.
- Acceptance criteria.
- Whether persistence or database changes are required.

## 8. Pull Requests

A pull request should:

- Explain the change and affected files.
- Reference related issues if applicable.
- Include a successful compile command.
- Describe manual GUI checks.
- Update README and related documents when behavior changes.
- Avoid unrelated formatting or file changes.

## 9. Testing Requirements

No automated test framework is currently configured. A change should at minimum compile. Network, map, export, and GUI changes should include manual evidence when runtime verification is available.

If tests are added, record the exact command in this document and in [TASK.md](TASK.md).

## 10. Code Review

Reviewers should check:

- Address and coordinate validation.
- Swing thread behavior.
- Loopback endpoint security.
- No secret or production address leakage.
- No unsupported feature claims.
- Documentation consistency.

## 11. Documentation

Keep [README.md](README.md), [PRD.md](PRD.md), [TECH_STACK.md](TECH_STACK.md), [ARCHITECTURE.md](ARCHITECTURE.md), [API_DOCUMENTATION.md](API_DOCUMENTATION.md), and [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) synchronized with implementation changes.
