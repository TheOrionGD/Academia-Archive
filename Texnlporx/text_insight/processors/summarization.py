"""
Summarization processor for the Texnlporx NLP system.
"""

import re
import math
from collections import Counter
from typing import Dict, Any, List
from text_insight.core.processor import BaseProcessor
from text_insight.models import AnalysisResult
from text_insight.config import NLPConfig
from text_insight.utils.nltk_helper import ensure_nltk_resource

class SummarizationProcessor(BaseProcessor):
    """Produces an extractive summary of the text based on sentence scoring."""
    
    def __init__(self, config: NLPConfig):
        self.config = config
        self.default_stopwords = {
            'a', 'an', 'the', 'and', 'or', 'but', 'if', 'then', 'else', 
            'when', 'up', 'so', 'too', 'very', 'just', 'with', 'for', 
            'at', 'of', 'on', 'in', 'to', 'from', 'by', 'about', 'as'
        }
        
    def process(self, text: str, context: Dict[str, Any], result: AnalysisResult) -> None:
        """
        Generate an extractive summary.
        
        Args:
            text: Raw input text.
            context: Shared context dictionary.
            result: AnalysisResult object updated with summary.
        """
        sentences = result.sentences or []
        num_summary_sents = self.config.summary_sentences
        
        if len(sentences) <= num_summary_sents:
            result.summary = " ".join(sentences)
            context['summary'] = result.summary
            return
            
        # Get stopwords
        stopwords = self.default_stopwords
        if ensure_nltk_resource('stopwords'):
            try:
                from nltk.corpus import stopwords as nltk_stopwords
                stopwords = set(nltk_stopwords.words('english')).union(self.default_stopwords)
            except Exception:
                pass
                
        # Count word frequencies across the whole document (ignoring stopwords)
        word_freqs = Counter()
        for sent in sentences:
            words = re.findall(r'\b\w+\b', sent.lower())
            filtered = [w for w in words if w not in stopwords and not w.isdigit()]
            word_freqs.update(filtered)
            
        # Maximum frequency for normalization
        max_freq = max(word_freqs.values()) if word_freqs else 1.0
        
        # Normalize frequencies
        norm_freqs = {word: freq / max_freq for word, freq in word_freqs.items()}
        
        # Score sentences
        sentence_scores = []
        for idx, sent in enumerate(sentences):
            words = re.findall(r'\b\w+\b', sent.lower())
            filtered = [w for w in words if w in norm_freqs]
            
            if not filtered:
                sentence_scores.append((idx, 0.0))
                continue
                
            score = sum(norm_freqs[w] for w in filtered)
            
            # Length penalty/normalization to prevent bias toward excessively long sentences
            # We divide by a soft logarithmic length divisor
            soft_len_divisor = 1.0 + math.log(len(words))
            normalized_score = score / soft_len_divisor
            
            sentence_scores.append((idx, normalized_score))
            
        # Sort sentences by score descending, take top N
        top_sents_meta = sorted(sentence_scores, key=lambda x: x[1], reverse=True)[:num_summary_sents]
        
        # Sort by their original index to preserve reading order/flow
        top_sents_sorted = sorted(top_sents_meta, key=lambda x: x[0])
        
        # Build summary
        summary_sentences = [sentences[idx] for idx, score in top_sents_sorted]
        result.summary = " ".join(summary_sentences)
        context['summary'] = result.summary
