"""
Readability scoring processor for the Texnlporx NLP system.
"""

import re
from typing import Dict, Any, List
from text_insight.core.processor import BaseProcessor
from text_insight.models import AnalysisResult, ReadabilityResult
from text_insight.config import NLPConfig

class ReadabilityProcessor(BaseProcessor):
    """Calculates Flesch Reading Ease and Flesch-Kincaid Grade Level scores."""
    
    def __init__(self, config: NLPConfig):
        self.config = config
        
    def process(self, text: str, context: Dict[str, Any], result: AnalysisResult) -> None:
        """
        Compute readability scores of the text.
        
        Args:
            text: Raw input text.
            context: Shared context dictionary.
            result: AnalysisResult object updated with readability scores.
        """
        sentences = result.sentences or [text]
        tokens = result.tokens or re.findall(r'\b\w+\b', text.lower())
        
        # Filter for words (ignore numbers and punctuation)
        words = [w for w in tokens if re.match(r'^[a-z]+$', w.lower())]
        
        num_sentences = len(sentences)
        num_words = len(words)
        
        if num_sentences == 0 or num_words == 0:
            result.readability = ReadabilityResult(
                flesch_reading_ease=0.0,
                flesch_kincaid_grade=0.0,
                reading_ease_description="No readable text available"
            )
            return
            
        # Syllable counting
        total_syllables = sum(self._count_syllables(w) for w in words)
        
        # Calculate scores
        # Flesch Reading Ease
        fre = 206.835 - 1.015 * (num_words / num_sentences) - 84.6 * (total_syllables / num_words)
        
        # Flesch-Kincaid Grade Level
        fkg = 0.39 * (num_words / num_sentences) + 11.8 * (total_syllables / num_words) - 15.59
        
        # Cap scores logically
        fre = max(0.0, min(100.0, fre))
        fkg = max(0.0, min(20.0, fkg))
        
        # Description translation
        description = self._get_fre_description(fre)
        
        result.readability = ReadabilityResult(
            flesch_reading_ease=round(fre, 2),
            flesch_kincaid_grade=round(fkg, 2),
            reading_ease_description=description
        )
        context['readability'] = result.readability

    def _count_syllables(self, word: str) -> int:
        """Heuristic for counting syllables in an English word."""
        w = word.lower().strip()
        if not w:
            return 0
        w = re.sub(r'[^a-z]', '', w)
        if not w:
            return 0
            
        vowels = "aeiouy"
        count = 0
        prev_is_vowel = False
        
        for char in w:
            is_vowel = char in vowels
            if is_vowel and not prev_is_vowel:
                count += 1
            prev_is_vowel = is_vowel
            
        # Handle silent 'e' at the end of word
        # exception: 'le' suffix usually counts as a syllable (e.g. table, simple)
        if w.endswith('e') and not w.endswith('le') and count > 1:
            count -= 1
            
        return max(1, count)
        
    def _get_fre_description(self, score: float) -> str:
        """Map Flesch Reading Ease score to a human-readable interpretation."""
        if score >= 90.0:
            return "Very Easy (5th grade level)"
        elif score >= 80.0:
            return "Easy (6th grade level)"
        elif score >= 70.0:
            return "Fairly Easy (7th grade level)"
        elif score >= 60.0:
            return "Standard (8th & 9th grade level)"
        elif score >= 50.0:
            return "Fairly Difficult (10th to 12th grade level)"
        elif score >= 30.0:
            return "Difficult (College level)"
        else:
            return "Very Difficult (College graduate level)"
