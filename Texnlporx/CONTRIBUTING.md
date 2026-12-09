# Contributing to Texnlporx

## Prerequisites and setup

Use Python and pip. The repository does not declare a supported Python version; see [TECH_STACK.md](TECH_STACK.md). From a clone of this repository:

```shell
python -m venv .venv
```

Activate the environment and install the declared dependencies:

```shell
python -m pip install -r requirements.txt
```

The tests are run from the repository root with:

```shell
python -m pytest tests/
```

No npm setup, frontend build, formatter, linter, or coverage tool is configured in the inspected repository. NLTK resources may be downloaded by application code at runtime.

## Workflow

Before making a change, review the related implementation, tests, and documentation. Use a focused branch and a descriptive commit subject; no formal branch naming or commit-message convention is defined in this repository. For a change, include a concise explanation of behavior, tests run (or why not run), and documentation updates when relevant. Open a pull request through the repository hosting workflow and respond to review feedback. No contribution templates or automated PR checks were verified.

## Quality and proposals

- Keep changes scoped and consistent with existing Python and static-web patterns.
- Add or update focused pytest coverage for behavior changes.
- Do not describe the browser simulation as connected to the Python analyzer.
- For larger feature proposals, discuss scope and expected behavior with maintainers before implementation. No separate proposal process is configured.
- Follow the [Code of Conduct](CODE_OF_CONDUCT.md). Report security concerns using [SECURITY.md](SECURITY.md), not a public issue containing exploit details.

Related: [README](README.md) · [Tasks](TASK.md) · [Acceptance criteria](ACCEPTANCE_CRITERIA.md) · [Security](SECURITY.md)
