"""
Configuration settings for the Texnlporx NLP system.
"""

from dataclasses import dataclass, field
from typing import Set

@dataclass
class NLPConfig:
    """Configuration settings for the Texnlporx NLP system."""
    
    # Keyword extraction settings
    num_keywords: int = 10
    keyword_strategy: str = "tfidf"  # Options: "tfidf", "rake", "frequency"
    
    # Text summarization settings
    summary_sentences: int = 3
    
    # Reading metrics settings (average words per minute)
    words_per_minute: int = 200
    
    # Caching options
    enable_cache: bool = True
    cache_maxsize: int = 128
    
    # Preprocessing default flags
    lowercase: bool = True
    remove_special_chars: bool = True
    remove_digits: bool = True
    
    # N-gram sizes to extract
    ngram_sizes: Set[int] = field(default_factory=lambda: {1, 2, 3})
    
    # Topic extraction settings
    num_topics: int = 3
    words_per_topic: int = 5
