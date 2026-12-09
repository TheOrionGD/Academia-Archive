"""
Texnlporx NLP library package.
Provides modular, production-grade text analysis utilities.
"""

from typing import Optional

from text_insight.config import NLPConfig
from text_insight.exceptions import NLPError, FileLoadError, ProcessorError, ConfigurationError
from text_insight.models import (
    AnalysisResult,
    SentimentResult,
    TextStatistics,
    EntityResult,
    ReadabilityResult,
    TopicResult
)
from text_insight.core.processor import BaseProcessor
from text_insight.core.pipeline import NLPPipeline
from text_insight.utils.file_loader import FileLoader

def analyze_text(text: str, config: Optional[NLPConfig] = None) -> AnalysisResult:
    """
    Analyze a string of raw text using the default pipeline.
    
    Args:
        text: Raw input text.
        config: Custom configuration settings.
        
    Returns:
        An AnalysisResult object containing all metrics.
    """
    pipeline = NLPPipeline(config)
    return pipeline.run(text)

def analyze_file(file_path: str, config: Optional[NLPConfig] = None, text_column: Optional[str] = None) -> AnalysisResult:
    """
    Load text from a supported file format and run analysis.
    
    Args:
        file_path: Path to the target file (TXT, CSV, JSON, PDF).
        config: Custom configuration settings.
        text_column: Target column for CSV or key for JSON (optional).
        
    Returns:
        An AnalysisResult object containing all metrics.
    """
    text = FileLoader.load(file_path, text_column=text_column)
    return analyze_text(text, config)

__all__ = [
    'NLPConfig',
    'NLPError',
    'FileLoadError',
    'ProcessorError',
    'ConfigurationError',
    'AnalysisResult',
    'SentimentResult',
    'TextStatistics',
    'EntityResult',
    'ReadabilityResult',
    'TopicResult',
    'BaseProcessor',
    'NLPPipeline',
    'FileLoader',
    'analyze_text',
    'analyze_file'
]
