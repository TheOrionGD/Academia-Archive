"""
Syntax processor for sentence splitting in the Texnlporx NLP system.
"""

import re
from typing import Dict, Any, List
from text_insight.core.processor import BaseProcessor
from text_insight.models import AnalysisResult
from text_insight.config import NLPConfig
from text_insight.utils.nltk_helper import ensure_nltk_resource

class SyntaxProcessor(BaseProcessor):
    """Handles sentence splitting using NLTK or regex lookbehinds."""
    
    def __init__(self, config: NLPConfig):
        self.config = config
        
    def process(self, text: str, context: Dict[str, Any], result: AnalysisResult) -> None:
        """
        Extract sentences from text.
        
        Args:
            text: Raw input text.
            context: Shared context dictionary.
            result: AnalysisResult object updated with sentences list.
        """
        sentences: List[str] = []
        
        if ensure_nltk_resource('punkt'):
            import nltk
            try:
                sentences = nltk.sent_tokenize(text)
            except Exception:
                sentences = self._fallback_sent_tokenize(text)
        else:
            sentences = self._fallback_sent_tokenize(text)
            
        result.sentences = [s.strip() for s in sentences if s.strip()]
        context['sentences'] = result.sentences
        
    def _fallback_sent_tokenize(self, text: str) -> List[str]:
        """Split text by sentence-ending punctuation using regex lookbehinds."""
        # Split by punctuation (. ! ?) followed by whitespace
        return re.split(r'(?<=[.!?])\s+', text)
