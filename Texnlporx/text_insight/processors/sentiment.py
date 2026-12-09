"""
Sentiment analysis processor for the Texnlporx NLP system.
"""

from typing import Dict, Any, Tuple
from text_insight.core.processor import BaseProcessor
from text_insight.models import AnalysisResult, SentimentResult
from text_insight.config import NLPConfig
from text_insight.utils.nltk_helper import ensure_nltk_resource

class SentimentProcessor(BaseProcessor):
    """Determines sentiment polarity, subjectivity, label, and confidence score."""
    
    def __init__(self, config: NLPConfig):
        self.config = config
        
        # Original word lists from parent project to preserve fallback compatibility
        self.positive_words = {
            'good', 'great', 'excellent', 'amazing', 'wonderful', 
            'fantastic', 'nice', 'love', 'like', 'best', 'happy', 
            'positive', 'awesome', 'brilliant', 'superb'
        }
        self.negative_words = {
            'bad', 'terrible', 'awful', 'horrible', 'hate', 'dislike', 
            'poor', 'worst', 'negative', 'sad', 'angry', 'annoying', 
            'stupid', 'boring', 'dull'
        }
        
    def process(self, text: str, context: Dict[str, Any], result: AnalysisResult) -> None:
        """
        Analyze sentiment of the input text.
        
        Args:
            text: Raw input text.
            context: Shared context dictionary.
            result: AnalysisResult object updated with sentiment results.
        """
        # Try TextBlob + VADER (industry-standard stronger Python approach)
        polarity, subjectivity, label, confidence = self._analyze_advanced(text)
        
        result.sentiment = SentimentResult(
            polarity=polarity,
            subjectivity=subjectivity,
            label=label,
            confidence=confidence
        )
        context['sentiment'] = result.sentiment
        
    def _analyze_advanced(self, text: str) -> Tuple[float, float, str, float]:
        """Perform sentiment analysis using TextBlob or NLTK VADER, falling back to rule-based counting."""
        # 1. Try TextBlob for polarity and subjectivity
        try:
            from textblob import TextBlob
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            subjectivity = blob.sentiment.subjectivity
            
            # Determine label
            if polarity > 0.05:
                label = "positive"
            elif polarity < -0.05:
                label = "negative"
            else:
                label = "neutral"
                
            # Confidence score can be defined as the distance of polarity from threshold + subjectivity context
            # We scale this between 0.0 and 1.0
            confidence = min(1.0, abs(polarity) + (1.0 - subjectivity) * 0.2 + 0.5)
            if label == "neutral":
                confidence = 1.0 - abs(polarity)
                
            return polarity, subjectivity, label, confidence
        except Exception:
            pass
            
        # 2. Try NLTK VADER
        if ensure_nltk_resource('vader_lexicon'):
            try:
                from nltk.sentiment.vader import SentimentIntensityAnalyzer
                sia = SentimentIntensityAnalyzer()
                scores = sia.polarity_scores(text)
                
                polarity = scores['compound']
                # VADER does not do subjectivity, we default to 0.5
                subjectivity = 0.5
                
                if polarity > 0.05:
                    label = "positive"
                elif polarity < -0.05:
                    label = "negative"
                else:
                    label = "neutral"
                    
                confidence = max(scores['pos'], scores['neg'], scores['neu'])
                return polarity, subjectivity, label, confidence
            except Exception:
                pass
                
        # 3. Fallback to Lexicon Word Counting (Preserving original functionality but upgraded)
        words = text.lower().split()
        if not words:
            return 0.0, 0.0, "neutral", 1.0
            
        pos_count = sum(1 for w in words if w in self.positive_words)
        neg_count = sum(1 for w in words if w in self.negative_words)
        total_words = len(words)
        
        polarity = (pos_count - neg_count) / total_words
        subjectivity = (pos_count + neg_count) / total_words
        
        if polarity > 0.0:
            label = "positive"
        elif polarity < 0.0:
            label = "negative"
        else:
            label = "neutral"
            
        # Fallback confidence based on the proportion of opinion words
        confidence = max(0.5, (pos_count + neg_count) / total_words)
        if label == "neutral" and pos_count == 0 and neg_count == 0:
            confidence = 1.0
            
        return polarity, subjectivity, label, confidence
