"""
Unit tests for the NLPPipeline class and pipeline orchestration.
"""

import pytest
from text_insight.config import NLPConfig
from text_insight.core.pipeline import NLPPipeline
from text_insight.exceptions import ProcessorError
from text_insight.core.processor import BaseProcessor
from text_insight.models import AnalysisResult

class ExceptionProcessor(BaseProcessor):
    """Dummy processor that throws an exception for testing error handling."""
    def process(self, text: str, context: dict, result: AnalysisResult) -> None:
        raise ValueError("Simulated processing error")

def test_pipeline_end_to_end():
    pipeline = NLPPipeline()
    text = (
        "Artificial Intelligence (AI) is transforming the world. "
        "OpenAI is leading the development of GPT models. "
        "It was founded in San Francisco, California. "
        "The software runs on computers. We are very happy with the results!"
    )
    result = pipeline.run(text)
    
    # Verify presence of all key results
    assert result.raw_text == text
    assert len(result.cleaned_text) > 0
    assert len(result.sentences) == 5
    assert len(result.tokens) > 0
    assert len(result.pos_tags) == len(result.tokens)
    assert result.sentiment is not None
    assert len(result.keywords) > 0
    assert result.readability is not None
    assert result.statistics is not None
    assert result.summary != ""
    assert len(result.topics) > 0

def test_pipeline_caching():
    config = NLPConfig(enable_cache=True)
    pipeline = NLPPipeline(config)
    text = "Caching is important for performance. Speed things up!"
    
    res1 = pipeline.run(text)
    
    # Run again and timing should indicate caching (actually we test identity of the returned object)
    res2 = pipeline.run(text)
    
    # The cache should return the exact same object reference if matched
    assert res1 is res2

def test_pipeline_cache_disabled():
    config = NLPConfig(enable_cache=False)
    pipeline = NLPPipeline(config)
    text = "No caching allowed here. Process each time."
    
    res1 = pipeline.run(text)
    res2 = pipeline.run(text)
    
    # Object reference should be different
    assert res1 is not res2

def test_pipeline_invalid_input():
    pipeline = NLPPipeline()
    with pytest.raises(TypeError):
        pipeline.run(12345)  # Input must be a string

def test_pipeline_processor_exception():
    # Construct pipeline with an failing processor
    pipeline = NLPPipeline(processors=[ExceptionProcessor()])
    with pytest.raises(ProcessorError):
        pipeline.run("Test text")
