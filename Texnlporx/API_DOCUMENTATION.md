# API Reference — Texnlporx

## API type and base URL

The implemented API is an in-process Python package API. There is no HTTP server, base URL, versioned route, webhook, or network API endpoint in this repository.

## Public functions

```python
analyze_text(text: str, config: Optional[NLPConfig] = None) -> AnalysisResult
analyze_file(
    file_path: str,
    config: Optional[NLPConfig] = None,
    text_column: Optional[str] = None,
) -> AnalysisResult
```

Import both from `text_insight`. `analyze_text` requires a string and delegates to a new `NLPPipeline`. `analyze_file` loads a file to a string, then uses the same analysis path. There are no HTTP headers, authentication, authorization, rate limits, or request/response transport formats.

### `analyze_text`

| Argument | Type | Required | Meaning |
|---|---|---:|---|
| `text` | `str` | Yes | Text to analyze. Non-string input causes `TypeError` in the pipeline. |
| `config` | `NLPConfig` or `None` | No | Configuration; defaults to `NLPConfig()`. |

Returns an `AnalysisResult`. The object can be serialized to a nested dictionary with `result.to_dict()`.

### `analyze_file`

| Argument | Type | Required | Meaning |
|---|---|---:|---|
| `file_path` | `str` | Yes | Path to an input file. |
| `config` | `NLPConfig` or `None` | No | Configuration for the pipeline. |
| `text_column` | `str` or `None` | No | CSV header name or JSON key to extract, when applicable. |

Supported extensions are `.txt`, `.csv`, `.json`, and `.pdf` (case-insensitive). Other extensions are read as plain text. CSV chooses a common text header when no name is supplied, otherwise the first column if no match is found. JSON searches common text keys and falls back to string values. PDF extraction tries `pypdf`, then `PyPDF2`. Exact parser behavior is implemented in `text_insight/utils/file_loader.py`.

## Configuration fields

`NLPConfig` fields and defaults:

| Field | Type | Default |
|---|---|---|
| `num_keywords` | `int` | `10` |
| `keyword_strategy` | `str` | `"tfidf"` (`"tfidf"`, `"rake"`, or frequency behavior for other values) |
| `summary_sentences` | `int` | `3` |
| `words_per_minute` | `int` | `200` |
| `enable_cache` | `bool` | `True` |
| `cache_maxsize` | `int` | `128` |
| `lowercase` | `bool` | `True` |
| `remove_special_chars` | `bool` | `True` |
| `remove_digits` | `bool` | `True` |
| `ngram_sizes` | `Set[int]` | `{1, 2, 3}` |
| `num_topics` | `int` | `3` |
| `words_per_topic` | `int` | `5` |

No environment-variable configuration is defined. See [.env.example](.env.example).

## Result structure

`AnalysisResult` fields and Python types:

| Field | Type |
|---|---|
| `raw_text` | `str` |
| `cleaned_text`, `language`, `summary` | `str` |
| `sentences`, `tokens`, `lemmas`, `stems`, `keywords` | `List[str]` |
| `pos_tags` | `List[Tuple[str, str]]` |
| `ngrams` | `Dict[str, List[str]]` |
| `sentiment` | `SentimentResult` (initially `None`) |
| `entities` | `List[EntityResult]` |
| `readability` | `ReadabilityResult` (initially `None`) |
| `topics` | `List[TopicResult]` |
| `statistics` | `TextStatistics` (initially `None`) |

The normal default pipeline populates the three nested values initially set to `None`. Nested model fields and types are listed in [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md); these are in-memory dataclasses, not database records.

Safe example:

```python
from text_insight import analyze_text

result = analyze_text("This example is intentionally short.")
payload = result.to_dict()
print(payload["raw_text"])
print(payload["sentiment"]["label"])
```

Returned numeric analysis values depend on processor execution and available NLP resources; no fixed response values are guaranteed.

## Errors and validation

- `TypeError`: `NLPPipeline.run` receives a non-string value.
- `FileNotFoundError`: file path does not exist (checked before loader parsing).
- `FileLoadError`: file reading or parsing fails after the existence check.
- `ProcessorError`: a processor in the pipeline raises an exception; the pipeline logs and wraps it.

`NLPError`, `ConfigurationError`, and `FileLoadError` are exported, but no additional config validation behavior is established by the inspected code. There is no HTTP error schema.

Related: [README](README.md) · [Architecture](ARCHITECTURE.md) · [Database and data models](DATABASE_SCHEMA.md) · [User flows](USER_FLOW.md) · [Acceptance criteria](ACCEPTANCE_CRITERIA.md)
