# Database and Data Models — Texnlporx

## Database status

No database engine, connection configuration, ORM, migration, seed script, or persistent application data store was found in the repository. There is no verified database schema to document. Input files are read for analysis; this does not imply that Texnlporx stores them or writes results to a database.

The optional `InMemoryCache` stores analysis results in a process-local LRU cache (default maximum size: 128) while enabled. It is not durable storage. The browser simulation has no `localStorage` or server-side persistence.

## Verified in-memory result models

These are Python dataclasses returned by the library, not persisted tables or collections:

| Model | Fields |
|---|---|
| `AnalysisResult` | `raw_text: str` (required); `cleaned_text: str = ""`; `language: str = "en"`; `sentences: List[str] = []`; `tokens: List[str] = []`; `lemmas: List[str] = []`; `stems: List[str] = []`; `pos_tags: List[Tuple[str, str]] = []`; `ngrams: Dict[str, List[str]] = {}`; `sentiment: SentimentResult = None`; `keywords: List[str] = []`; `entities: List[EntityResult] = []`; `readability: ReadabilityResult = None`; `topics: List[TopicResult] = []`; `summary: str = ""`; `statistics: TextStatistics = None`. |
| `SentimentResult` | `polarity: float`, `subjectivity: float`, `label: str`, `confidence: float`. |
| `TextStatistics` | `character_count: int`, `word_count: int`, `unique_word_count: int`, `sentence_count: int`, `average_sentence_length: float`, `vocabulary_richness: float`, `reading_time_minutes: float`. |
| `EntityResult` | `text: str`, `label: str`, `start_char: int`, `end_char: int`. |
| `ReadabilityResult` | `flesch_reading_ease: float`, `flesch_kincaid_grade: float`, `reading_ease_description: str`. |
| `TopicResult` | `topic_id: int`, `top_words: List[Dict[str, Any]]` containing `word` and `weight` entries. |

`AnalysisResult` contains lists of sentences/tokens/lemmas/stems/keywords, POS-tag tuples, an n-gram dictionary, entity/topic lists, a summary string, and nested sentiment/readability/statistics values. The latter three values initialize as `None` and are populated by the default pipeline. `to_dict()` uses `dataclasses.asdict`.

## Integrity, lifecycle, migrations, and examples

No database constraints, indexes, migrations, seed data, or persistence lifecycle apply. The model declarations do not define runtime validation constraints beyond Python dataclass construction. Safe example: an analysis result for `"A short sample."` has `raw_text` set to that string and the other fields populated by processors; values depend on available resources and are not shown as a fixed fixture.

Related: [README](README.md) · [Architecture](ARCHITECTURE.md) · [API](API_DOCUMENTATION.md) · [Technology stack](TECH_STACK.md)
