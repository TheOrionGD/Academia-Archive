"""
Unit tests for Texnlporx processors.
"""

import pytest
from text_insight.config import NLPConfig
from text_insight.models import AnalysisResult, SentimentResult
from text_insight.processors.cleaning import CleaningProcessor
from text_insight.processors.syntax import SyntaxProcessor
from text_insight.processors.tokenization import TokenizationProcessor
from text_insight.processors.sentiment import SentimentProcessor
from text_insight.processors.keywords import KeywordProcessor
from text_insight.processors.readability import ReadabilityProcessor
from text_insight.processors.topics import TopicProcessor
from text_insight.processors.summarization import SummarizationProcessor
from text_insight.processors.stats import StatsProcessor

def test_cleaning_processor():
    config = NLPConfig(lowercase=True, remove_special_chars=True, remove_digits=True)
    proc = CleaningProcessor(config)
    res = AnalysisResult(raw_text="Hello 123 World!!!", cleaned_text="")
    proc.process("Hello 123 World!!!", {}, res)
    assert res.cleaned_text == "hello world"

def test_syntax_processor():
    config = NLPConfig()
    proc = SyntaxProcessor(config)
    res = AnalysisResult(raw_text="Hello world. This is a test. Python is great!", cleaned_text="")
    proc.process(res.raw_text, {}, res)
    assert len(res.sentences) == 3
    assert res.sentences[0] == "Hello world."
    assert res.sentences[1] == "This is a test."
    assert res.sentences[2] == "Python is great!"

def test_tokenization_processor():
    config = NLPConfig(ngram_sizes={1, 2})
    proc = TokenizationProcessor(config)
    res = AnalysisResult(raw_text="The three quick brown foxes jumped.", cleaned_text="the three quick brown foxes jumped")
    context = {}
    proc.process(res.raw_text, context, res)
    
    assert len(res.tokens) == 6
    assert "foxes" in res.tokens
    assert "jumped" in res.tokens
    assert len(res.stems) == len(res.tokens)
    assert len(res.lemmas) == len(res.tokens)
    assert "unigrams" in res.ngrams
    assert "bigrams" in res.ngrams
    assert len(res.ngrams["bigrams"]) == 5
    assert len(context.get('filtered_words', [])) > 0

def test_sentiment_processor():
    config = NLPConfig()
    proc = SentimentProcessor(config)
    res = AnalysisResult(raw_text="This is an excellent, wonderful, and happy day!", cleaned_text="this is an excellent wonderful and happy day")
    proc.process(res.raw_text, {}, res)
    
    assert res.sentiment is not None
    assert res.sentiment.polarity > 0
    assert res.sentiment.label == "positive"
    assert 0.0 <= res.sentiment.confidence <= 1.0

def test_keyword_processor_tfidf():
    config = NLPConfig(num_keywords=2, keyword_strategy="tfidf")
    proc = KeywordProcessor(config)
    res = AnalysisResult(raw_text="Python coding. Python testing. Java programming.", cleaned_text="")
    res.sentences = ["Python coding.", "Python testing.", "Java programming."]
    context = {"filtered_words": ["python", "coding", "python", "testing", "java", "programming"]}
    proc.process(res.raw_text, context, res)
    
    assert len(res.keywords) <= 2
    assert "python" in res.keywords

def test_keyword_processor_rake():
    config = NLPConfig(num_keywords=2, keyword_strategy="rake")
    proc = KeywordProcessor(config)
    res = AnalysisResult(raw_text="Natural language processing is fun and automated keyword extraction works.", cleaned_text="")
    res.sentences = ["Natural language processing is fun.", "Automated keyword extraction works."]
    context = {}
    proc.process(res.raw_text, context, res)
    
    assert len(res.keywords) <= 2
    # RAKE extracts candidate phrases
    assert any("language" in kw or "keyword" in kw for kw in res.keywords)

def test_readability_processor():
    config = NLPConfig()
    proc = ReadabilityProcessor(config)
    res = AnalysisResult(raw_text="The book is easy. It has simple words.", cleaned_text="")
    res.sentences = ["The book is easy.", "It has simple words."]
    res.tokens = ["the", "book", "is", "easy", "it", "has", "simple", "words"]
    proc.process(res.raw_text, {}, res)
    
    assert res.readability is not None
    assert res.readability.flesch_reading_ease > 50.0
    assert res.readability.flesch_kincaid_grade > 0.0
    assert res.readability.reading_ease_description != ""

def test_topic_processor():
    config = NLPConfig(num_topics=2, words_per_topic=2)
    proc = TopicProcessor(config)
    res = AnalysisResult(raw_text="Apples grow on trees. Bananas grow on trees. Neural networks learn data. Deep learning processes data.", cleaned_text="")
    res.sentences = [
        "Apples grow on trees.",
        "Bananas grow on trees.",
        "Neural networks learn data.",
        "Deep learning processes data."
    ]
    proc.process(res.raw_text, {}, res)
    
    # We should have at least 1 topic found
    assert len(res.topics) > 0
    assert len(res.topics[0].top_words) <= 2

def test_summarization_processor():
    config = NLPConfig(summary_sentences=2)
    proc = SummarizationProcessor(config)
    res = AnalysisResult(raw_text="", cleaned_text="")
    res.sentences = [
        "Python is a high-level programming language.",
        "It is widely used for artificial intelligence and machine learning.",
        "Web development also uses Python frameworks like Django.",
        "This is an extra sentence for padding.",
        "This is a last sentence."
    ]
    proc.process("", {}, res)
    
    # Check that summary has exactly 2 sentences
    summary_sents = res.summary.split(". ")
    assert len(summary_sents) == 2

def test_stats_processor():
    config = NLPConfig(words_per_minute=200)
    proc = StatsProcessor(config)
    res = AnalysisResult(raw_text="Hello World. Hello NLP.", cleaned_text="")
    res.sentences = ["Hello World.", "Hello NLP."]
    res.tokens = ["hello", "world", "hello", "nlp"]
    proc.process(res.raw_text, {}, res)
    
    assert res.statistics is not None
    assert res.statistics.character_count == len("Hello World. Hello NLP.")
    assert res.statistics.word_count == 4
    assert res.statistics.unique_word_count == 3
    assert res.statistics.sentence_count == 2
    assert res.statistics.vocabulary_richness == 0.75
    assert res.statistics.reading_time_minutes > 0.0
