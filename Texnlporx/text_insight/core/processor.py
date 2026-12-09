"""
Base processor interface for the Texnlporx NLP system.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
from text_insight.models import AnalysisResult

class BaseProcessor(ABC):
    """Abstract base class for all text processing pipeline components."""
    
    @abstractmethod
    def process(self, text: str, context: Dict[str, Any], result: AnalysisResult) -> None:
        """
        Process the input text, updates the context and analysis results.
        
        Args:
            text: The input raw text to analyze.
            context: A shared dictionary containing intermediate analysis state.
            result: The AnalysisResult data model updated in-place.
        """
        pass
