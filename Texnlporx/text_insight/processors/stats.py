"""
Statistics processor for the Texnlporx NLP system.
"""

import re
from typing import Dict, Any
from text_insight.core.processor import BaseProcessor
from text_insight.models import AnalysisResult, TextStatistics
from text_insight.config import NLPConfig

class StatsProcessor(BaseProcessor):
    """Computes text metrics: character counts, word counts, sentence lengths, and reading time."""
    
    def __init__(self, config: NLPConfig):
        self.config = config
        
    def process(self, text: str, context: Dict[str, Any], result: AnalysisResult) -> None:
        """
        Calculate text statistics.
        
        Args:
            text: Raw input text.
            context: Shared context dictionary.
            result: AnalysisResult object updated with statistics.
        """
        # Character count of raw text
        char_count = len(text)
        
        # Word count from tokenized words
        tokens = result.tokens or re.findall(r'\b\w+\b', text.lower())
        words = [w for w in tokens if re.match(r'^\w+$', w)]
        word_count = len(words)
        
        # Unique words
        unique_words = len(set(w.lower() for w in words))
        
        # Sentence count
        sentence_count = len(result.sentences) if result.sentences else 1
        
        # Average sentence length (words per sentence)
        avg_sent_len = word_count / sentence_count if sentence_count > 0 else 0.0
        
        # Vocabulary richness (ratio of unique words to total words)
        richness = unique_words / word_count if word_count > 0 else 0.0
        
        # Reading time estimate (minutes)
        reading_time = word_count / self.config.words_per_minute
        
        # Language detection (add it to result since we have langdetect installed)
        language = "en"
        try:
            from langdetect import detect
            # Only detect if text has some alphanumeric characters
            if any(c.isalnum() for c in text):
                language = detect(text)
        except Exception:
            pass
        result.language = language
        
        result.statistics = TextStatistics(
            character_count=char_count,
            word_count=word_count,
            unique_word_count=unique_words,
            sentence_count=sentence_count,
            average_sentence_length=round(avg_sent_len, 2),
            vocabulary_richness=round(richness, 4),
            reading_time_minutes=round(reading_time, 2)
        )
        context['statistics'] = result.statistics
