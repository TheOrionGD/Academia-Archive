"""
Data models representing the structured results of the Texnlporx NLP system.
"""

from dataclasses import dataclass, asdict, field
from typing import List, Dict, Tuple, Any

@dataclass
class SentimentResult:
    """Structure for sentiment analysis results."""
    polarity: float
    subjectivity: float
    label: str  # 'positive', 'neutral', 'negative'
    confidence: float

@dataclass
class TextStatistics:
    """Structure for text statistical metrics."""
    character_count: int
    word_count: int
    unique_word_count: int
    sentence_count: int
    average_sentence_length: float
    vocabulary_richness: float
    reading_time_minutes: float

@dataclass
class EntityResult:
    """Structure for a single named entity."""
    text: str
    label: str
    start_char: int
    end_char: int

@dataclass
class ReadabilityResult:
    """Structure for readability scoring results."""
    flesch_reading_ease: float
    flesch_kincaid_grade: float
    reading_ease_description: str

@dataclass
class TopicResult:
    """Structure for a single discovered topic."""
    topic_id: int
    top_words: List[Dict[str, Any]]  # List of {'word': str, 'weight': float}

@dataclass
class AnalysisResult:
    """Consolidated structure containing all text analysis output."""
    raw_text: str
    cleaned_text: str = ""
    language: str = "en"
    sentences: List[str] = field(default_factory=list)
    tokens: List[str] = field(default_factory=list)
    lemmas: List[str] = field(default_factory=list)
    stems: List[str] = field(default_factory=list)
    pos_tags: List[Tuple[str, str]] = field(default_factory=list)
    ngrams: Dict[str, List[str]] = field(default_factory=dict)
    sentiment: SentimentResult = None
    keywords: List[str] = field(default_factory=list)
    entities: List[EntityResult] = field(default_factory=list)
    readability: ReadabilityResult = None
    topics: List[TopicResult] = field(default_factory=list)
    summary: str = ""
    statistics: TextStatistics = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert the analysis result into a JSON-compatible dictionary."""
        return asdict(self)
