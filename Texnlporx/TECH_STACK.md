# Technology Stack — Texnlporx

## Languages and runtime

- Python is used by the analysis package, CLI, examples, and tests. No Python version is declared in packaging metadata; `start.bat` asks for Python 3.12+ while the README's former badge is not treated as compatibility evidence.
- HTML, CSS, and JavaScript implement the static browser simulation.
- Windows batch syntax is used by `start.bat`.

## Packages and declared versions

`requirements.txt` contains minimum-version constraints, not exact pins. There is no lockfile.

| Package | Declared floor | Observed use |
|---|---:|---|
| `nltk` | 3.9.1 | Sentence/word tokenization, POS tagging, stemming, lemmatization, optional NER/stopwords/VADER; helper requests some NLTK data resources. |
| `textblob` | 0.18.0 | Primary sentiment implementation when import/analysis succeeds. |
| `langdetect` | 1.0.9 | Language detection in the statistics processor; falls back to `"en"` on errors. |
| `pypdf` | 4.0.0 | Preferred PDF text extractor. |
| `PyPDF2` | 3.0.0 | PDF extraction fallback. |
| `numpy` | 1.26.0 | NumPy SVD fallback for topic extraction. |
| `scikit-learn` | 1.4.0 | Topic modeling via LDA; TF-IDF keyword extraction is implemented directly in Python. |
| `scipy` | 1.12.0 | Explicit runtime requirement; no direct import was observed in the inspected application source. |
| `pytest` | 8.0.0 | Test runner used by the repository tests and Windows menu script. |

## Frameworks, services, and tools

- The Python application uses its own package and processor pipeline; no HTTP backend framework, database driver, authentication library, or AI service client is configured.
- The browser UI is vanilla HTML/CSS/JavaScript, not a React application. Google Fonts are imported by the stylesheet and therefore are an external browser resource.
- Build/package metadata, lockfiles, container definitions, CI configuration, and deployment automation were not identified in the inspected repository.
- `start.bat` is a Windows launcher that checks imports and may run `pip install -r requirements.txt` if dependencies are missing. It is not a cross-platform installer.

## Configured versus operationally verified

The dependencies and source-level integrations above are configured in code. They were not installed or executed during this documentation task. NLTK data availability, PDF extraction against real files, browser font retrieval, and package compatibility at the declared floors are unverified. See [TASK.md](TASK.md) for the current verification state.

Related: [README](README.md) · [Architecture](ARCHITECTURE.md) · [API](API_DOCUMENTATION.md) · [Environment template](.env.example)
