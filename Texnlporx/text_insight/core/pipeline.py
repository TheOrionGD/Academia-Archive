"""
Orchestration pipeline for executing NLP processors in the Texnlporx system.
"""

import logging
import time
from typing import List, Dict, Any, Optional

from text_insight.config import NLPConfig
from text_insight.models import AnalysisResult
from text_insight.core.processor import BaseProcessor
from text_insight.exceptions import ProcessorError
from text_insight.utils.cache import InMemoryCache

logger = logging.getLogger("text_insight.pipeline")

class NLPPipeline:
    """Orchestrates the sequential execution of text processors."""
    
    def __init__(self, config: Optional[NLPConfig] = None, processors: Optional[List[BaseProcessor]] = None):
        self.config = config or NLPConfig()
        self.processors = processors if processors is not None else []
        self.cache = InMemoryCache(maxsize=self.config.cache_maxsize) if self.config.enable_cache else None
        
        # Load default processors if none are provided
        if not self.processors:
            self._load_default_processors()
            
    def _load_default_processors(self) -> None:
        """Register the default suite of NLP processors."""
        # Dynamic imports inside method to avoid circular references and lazy-load modules
        from text_insight.processors.cleaning import CleaningProcessor
        from text_insight.processors.syntax import SyntaxProcessor
        from text_insight.processors.tokenization import TokenizationProcessor
        from text_insight.processors.ner import NERProcessor
        from text_insight.processors.sentiment import SentimentProcessor
        from text_insight.processors.keywords import KeywordProcessor
        from text_insight.processors.readability import ReadabilityProcessor
        from text_insight.processors.topics import TopicProcessor
        from text_insight.processors.summarization import SummarizationProcessor
        from text_insight.processors.stats import StatsProcessor
        
        self.processors = [
            CleaningProcessor(self.config),
            SyntaxProcessor(self.config),      # Splitting and POS tagging
            TokenizationProcessor(self.config),  # Tokenization, stems, lemmas, ngrams
            NERProcessor(self.config),           # Entity extraction
            SentimentProcessor(self.config),     # Polarity and confidence
            KeywordProcessor(self.config),       # Keywords (TF-IDF, RAKE, frequency)
            ReadabilityProcessor(self.config),   # Readability scores
            TopicProcessor(self.config),         # Topic discovery
            SummarizationProcessor(self.config), # Extractive summarization
            StatsProcessor(self.config)          # Statistics collection
        ]
        
    def add_processor(self, processor: BaseProcessor) -> None:
        """Add a custom processor to the pipeline."""
        self.processors.append(processor)
        
    def run(self, text: str) -> AnalysisResult:
        """
        Runs the input text through the pipeline of processors.
        
        Args:
            text: Raw input text string.
            
        Returns:
            An AnalysisResult object containing all processed data.
            
        Raises:
            TypeError: If input text is not a string.
            ProcessorError: If any processor fails during execution.
        """
        if not isinstance(text, str):
            raise TypeError("Pipeline input must be a string")
            
        if self.cache:
            cached_res = self.cache.get(text)
            if cached_res is not None:
                logger.info("Retrieved analysis results from cache.")
                return cached_res
                
        logger.info("Running NLP pipeline for text of length %d", len(text))
        start_time = time.perf_counter()
        
        context: Dict[str, Any] = {}
        result = AnalysisResult(
            raw_text=text,
            cleaned_text="",
            language="en"
        )
        
        for processor in self.processors:
            proc_name = processor.__class__.__name__
            logger.debug("Running processor: %s", proc_name)
            p_start = time.perf_counter()
            try:
                processor.process(text, context, result)
            except Exception as e:
                logger.error("Error in processor %s: %s", proc_name, str(e), exc_info=True)
                raise ProcessorError(f"Processor {proc_name} failed: {str(e)}") from e
            p_end = time.perf_counter()
            logger.debug("Finished %s in %.4f seconds", proc_name, p_end - p_start)
            
        end_time = time.perf_counter()
        logger.info("NLP pipeline execution completed in %.4f seconds", end_time - start_time)
        
        if self.cache:
            self.cache.set(text, result)
            
        return result
