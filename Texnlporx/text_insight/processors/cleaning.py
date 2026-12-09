"""
Cleaning processor for the Texnlporx NLP system.
"""

import re
from typing import Dict, Any
from text_insight.core.processor import BaseProcessor
from text_insight.models import AnalysisResult
from text_insight.config import NLPConfig

class CleaningProcessor(BaseProcessor):
    """Cleans and normalizes text based on configuration settings."""
    
    def __init__(self, config: NLPConfig):
        self.config = config
        
    def process(self, text: str, context: Dict[str, Any], result: AnalysisResult) -> None:
        """
        Clean the input text.
        
        Args:
            text: Raw input text.
            context: Shared context dictionary.
            result: AnalysisResult object updated with cleaned text.
        """
        cleaned = text
        
        if self.config.lowercase:
            cleaned = cleaned.lower()
            
        if self.config.remove_special_chars:
            # Replace non-word characters with spaces
            cleaned = re.sub(r'\W+', ' ', cleaned)
            
        if self.config.remove_digits:
            # Remove digits
            cleaned = re.sub(r'\d+', '', cleaned)
            
        # Collapse multiple spaces
        cleaned = re.sub(r'\s+', ' ', cleaned)
            
        result.cleaned_text = cleaned.strip()
        # Keep track of original text cleaning logic output in context
        context['cleaned_text'] = result.cleaned_text
