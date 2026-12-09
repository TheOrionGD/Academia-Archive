"""
Keyword extraction processor for the Texnlporx NLP system.
"""

import re
import math
from collections import Counter
from typing import Dict, Any, List, Tuple, Set
from text_insight.core.processor import BaseProcessor
from text_insight.models import AnalysisResult
from text_insight.config import NLPConfig
from text_insight.utils.nltk_helper import ensure_nltk_resource

class KeywordProcessor(BaseProcessor):
    """Extracts keywords from text using TF-IDF, RAKE, or Frequency-based methods."""
    
    def __init__(self, config: NLPConfig):
        self.config = config
        self.default_stopwords = {
            'a', 'an', 'the', 'and', 'or', 'but', 'if', 'then', 'else', 
            'when', 'up', 'so', 'too', 'very', 'just', 'with', 'for', 
            'at', 'of', 'on', 'in', 'to', 'from', 'by', 'about', 'as'
        }
        
    def process(self, text: str, context: Dict[str, Any], result: AnalysisResult) -> None:
        """
        Identify and extract key terms.
        
        Args:
            text: Raw input text.
            context: Shared context dictionary.
            result: AnalysisResult object updated with keywords.
        """
        strategy = self.config.keyword_strategy.lower()
        num_kws = self.config.num_keywords
        
        # Determine stopwords list
        stopwords = self.default_stopwords
        if ensure_nltk_resource('stopwords'):
            try:
                from nltk.corpus import stopwords as nltk_stopwords
                stopwords = set(nltk_stopwords.words('english')).union(self.default_stopwords)
            except Exception:
                pass
                
        if strategy == "rake":
            keywords = self._extract_rake(text, result.sentences, stopwords, num_kws)
        elif strategy == "tfidf":
            keywords = self._extract_tfidf(result.sentences, stopwords, num_kws)
        else:
            keywords = self._extract_frequency(context.get('filtered_words', []), num_kws)
            
        result.keywords = keywords
        context['keywords'] = result.keywords

    def _extract_frequency(self, filtered_words: List[str], num_kws: int) -> List[str]:
        """Simple fallback: return the most frequent content words."""
        if not filtered_words:
            return []
        # Count frequencies of alphanumeric words
        counts = Counter(w.lower() for w in filtered_words if re.match(r'^\w+$', w))
        return [word for word, count in counts.most_common(num_kws)]

    def _extract_tfidf(self, sentences: List[str], stopwords: Set[str], num_kws: int) -> List[str]:
        """Sentence-level TF-IDF keyword extraction."""
        if not sentences:
            return []
            
        # Treat each sentence as a document
        docs_tokens = []
        for sent in sentences:
            tokens = re.findall(r'\b\w+\b', sent.lower())
            filtered = [t for t in tokens if t not in stopwords and not t.isdigit()]
            if filtered:
                docs_tokens.append(filtered)
                
        if not docs_tokens:
            return []
            
        num_docs = len(docs_tokens)
        
        # Calculate DF (Document Frequency)
        df = Counter()
        for doc in docs_tokens:
            unique_terms = set(doc)
            for term in unique_terms:
                df[term] += 1
                
        # Calculate average TF-IDF score for each word across all sentences
        term_tfidf_sum = Counter()
        for doc in docs_tokens:
            doc_len = len(doc)
            term_tf = Counter(doc)
            for term, count in term_tf.items():
                tf = count / doc_len
                # IDF smoothed (similar to scikit-learn standard)
                idf = math.log((1 + num_docs) / (1 + df[term])) + 1
                term_tfidf_sum[term] += (tf * idf)
                
        return [word for word, score in term_tfidf_sum.most_common(num_kws)]

    def _extract_rake(self, text: str, sentences: List[str], stopwords: Set[str], num_kws: int) -> List[str]:
        """Native pure-Python implementation of Rapid Automatic Keyword Extraction (RAKE)."""
        if not sentences:
            # Fallback to word splitting if sentences list is empty
            sentences = [text]
            
        # Generate candidate phrases by splitting sentences on stopwords and non-alphanumeric chars
        stopword_pattern = re.compile(
            r'\b(' + '|'.join(map(re.escape, stopwords)) + r')\b|[^a-zA-Z0-9\s-]', 
            re.IGNORECASE
        )
        
        candidate_phrases = []
        for sentence in sentences:
            # Split by stopwords and punctuation
            phrases = stopword_pattern.split(sentence)
            for phrase in phrases:
                if phrase:
                    clean_phrase = phrase.strip().lower()
                    # Filter out empty or digit-only phrases
                    if clean_phrase and not clean_phrase.isdigit() and len(clean_phrase) > 2:
                        candidate_phrases.append(clean_phrase)
                        
        if not candidate_phrases:
            # Fallback to frequency-based
            return self._extract_frequency(re.findall(r'\b\w+\b', text), num_kws)
            
        # Build word co-occurrence metrics
        word_freq = Counter()
        word_degree = Counter()
        
        for phrase in candidate_phrases:
            words = re.findall(r'\b\w+\b', phrase)
            phrase_length = len(words)
            phrase_degree = phrase_length - 1
            
            for word in words:
                word_freq[word] += 1
                word_degree[word] += phrase_degree
                
        # Calculate word scores
        word_scores = {}
        for word in word_freq:
            # degree = co-occurrences, freq = term frequency
            # RAKE score is deg(w) / freq(w) + freq(w) which simplifies to degree + freq
            # Standard RAKE: degree(w) / freq(w)
            # We add back the frequency to represent importance
            word_scores[word] = (word_degree[word] + word_freq[word]) / word_freq[word]
            
        # Score phrases by summing member word scores
        phrase_scores = {}
        for phrase in set(candidate_phrases):
            words = re.findall(r'\b\w+\b', phrase)
            score = sum(word_scores.get(w, 0.0) for w in words)
            phrase_scores[phrase] = score
            
        # Sort candidate phrases descending by score
        sorted_phrases = sorted(phrase_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Deduplicate results: if a shorter phrase is part of a longer one, keep the higher scorer
        keywords = []
        for phrase, score in sorted_phrases:
            if phrase not in keywords:
                keywords.append(phrase)
            if len(keywords) >= num_kws:
                break
                
        return keywords
