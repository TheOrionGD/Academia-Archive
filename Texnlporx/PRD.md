# Product Requirements Document — Texnlporx

## Product overview and vision

Texnlporx is a local Python library for deriving structured text-analysis results, with a prompt-based CLI and a standalone browser simulation. Its stated project purpose is to make common text-analysis operations available through a modular pipeline. The browser simulation is illustrative only and is not an application client.

## Problem and objectives

Unstructured text can be inconvenient to inspect manually. The implemented objective is to provide reusable local operations for text cleanup, linguistic features, sentiment, keywords, readability, topic extraction, summaries, and basic statistics. The repository does not establish performance, accuracy, accessibility, or business-impact targets.

## Users and use cases

No validated personas, user research, or role system is present in the repository. The following are use-case descriptions rather than claims about an established audience:

- A Python developer calls the library to analyze a string or supported file.
- A person runs `main.py` and enters one text string for display in a terminal.
- A visitor views the static browser simulation to see illustrative output.

## Functional requirements and status

| ID | Requirement | Status and evidence |
|---|---|---|
| FR-01 | Analyze a string through the default processing pipeline. | Implemented: `text_insight.analyze_text` and `NLPPipeline.run`. Automated runtime verification not run for this documentation update. |
| FR-02 | Configure keyword strategy/count, summary sentence count, cache, preprocessing, n-grams, and topics. | Implemented fields in `NLPConfig`; effect depends on each processor and available optional NLTK data. |
| FR-03 | Load text from TXT, CSV, JSON, PDF, and otherwise read as plain text. | Implemented in `FileLoader`; PDF extraction and external NLTK resources are not operationally verified here. |
| FR-04 | Return structured linguistic, sentiment, keyword, entity, readability, topic, summary, and statistics results. | Implemented fields in `AnalysisResult`; results may use fallbacks when resources are unavailable. |
| FR-05 | Prompt for and print analysis of one text input. | Implemented in `main.py`; interactive execution not verified here. |
| FR-06 | Demonstrate text analysis, configuration/cache, and CSV loading. | Demonstration code exists in `example.py`; not run here. |
| FR-07 | Provide a browser UI that analyzes text using the Python pipeline. | Not implemented. `web_gui/` prints hard-coded simulated output in the browser. |
| FR-08 | Provide HTTP endpoints, accounts, authorization, or database persistence. | Not implemented in the inspected repository. |

## Non-functional requirements

- Local Python execution is the library/CLI model; the code requests NLTK downloads when some resources are missing, so first use may require network access.
- The pipeline uses a configurable in-memory LRU cache by default; it is process-local and not durable.
- No defined availability, throughput, maximum input size, security certification, or accuracy guarantee was found.
- No deployment or production hosting configuration is present.

## User stories

- As a Python caller, I can pass a string to `analyze_text` and inspect the returned `AnalysisResult`.
- As a Python caller, I can load a supported file with `analyze_file`.
- As a CLI user, I can enter a non-empty string and view a formatted analysis.
- As a developer, I can pass an `NLPConfig` to customize supported pipeline settings.

## Scope, limitations, dependencies, and constraints

In scope: the local Python package, command-line wrapper, file-loading utility, sample script, static browser simulation, and existing pytest tests. Out of scope/not implemented: HTTP service, persistence database, identity/roles, production deployment, and live Python-backed web UI.

Runtime packages and floors are listed in [requirements.txt](requirements.txt) and summarized in [TECH_STACK.md](TECH_STACK.md). Python version compatibility is not declared in project metadata. Some NLTK resource acquisition requires external access; no service credentials or environment variables are configured.

The previous README listed Hugging Face model integration, a REST API, a React UI, and distributed processing as future aspirations. These are unimplemented and not verified as approved or scheduled roadmap commitments.

## Success criteria and verification status

Functional expectations are made testable in [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md). Tests exist under `tests/`, but were not executed for this documentation-only task. Therefore test outcomes and operational behavior remain unverified here. No quantitative product success metric or committed roadmap was identified.

Related: [README](README.md) · [Design](DESIGN.md) · [Architecture](ARCHITECTURE.md) · [API](API_DOCUMENTATION.md) · [User flows](USER_FLOW.md) · [Tasks](TASK.md)
