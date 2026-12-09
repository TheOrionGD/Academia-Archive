"""
Topic extraction processor for the Texnlporx NLP system.
"""

import re
import math
from collections import Counter
from typing import Dict, Any, List, Tuple, Set
import numpy as np

from text_insight.core.processor import BaseProcessor
from text_insight.models import AnalysisResult, TopicResult
from text_insight.config import NLPConfig
from text_insight.utils.nltk_helper import ensure_nltk_resource

class TopicProcessor(BaseProcessor):
    """Extracts thematic topics from the text using LDA or LSA/SVD fallbacks."""
    
    def __init__(self, config: NLPConfig):
        self.config = config
        self.default_stopwords = {
            'a', 'an', 'the', 'and', 'or', 'but', 'if', 'then', 'else', 
            'when', 'up', 'so', 'too', 'very', 'just', 'with', 'for', 
            'at', 'of', 'on', 'in', 'to', 'from', 'by', 'about', 'as'
        }
        
    def process(self, text: str, context: Dict[str, Any], result: AnalysisResult) -> None:
        """
        Extract topics from the sentences.
        
        Args:
            text: Raw input text.
            context: Shared context dictionary.
            result: AnalysisResult object updated with extracted topics.
        """
        num_topics = self.config.num_topics
        words_per_topic = self.config.words_per_topic
        sentences = result.sentences or [text]
        
        # Stopwords
        stopwords = self.default_stopwords
        if ensure_nltk_resource('stopwords'):
            try:
                from nltk.corpus import stopwords as nltk_stopwords
                stopwords = set(nltk_stopwords.words('english')).union(self.default_stopwords)
            except Exception:
                pass
                
        topics: List[TopicResult] = []
        
        # 1. Try scikit-learn LDA/NMF if available
        try:
            topics = self._extract_sklearn_lda(sentences, stopwords, num_topics, words_per_topic)
        except Exception:
            # 2. Fall back to pure NumPy LSA (SVD)
            try:
                topics = self._extract_numpy_lsa(sentences, stopwords, num_topics, words_per_topic)
            except Exception:
                pass
                
        result.topics = topics
        context['topics'] = result.topics

    def _extract_sklearn_lda(self, sentences: List[str], stopwords: Set[str], num_topics: int, words_per_topic: int) -> List[TopicResult]:
        """Use scikit-learn LDA for topic modeling."""
        if len(sentences) < num_topics:
            raise ValueError("Too few sentences for LDA")
            
        from sklearn.feature_extraction.text import CountVectorizer
        from sklearn.decomposition import LatentDirichletAllocation
        
        # Vectorize sentences
        vectorizer = CountVectorizer(stop_words=list(stopwords), token_pattern=r'\b[a-z]{3,}\b')
        dtm = vectorizer.fit_transform(sentences)
        
        if dtm.shape[1] < words_per_topic:
            raise ValueError("Vocabulary too small")
            
        # Fit LDA
        lda = LatentDirichletAllocation(n_components=num_topics, random_state=42)
        lda.fit(dtm)
        
        feature_names = vectorizer.get_feature_names_out()
        topics = []
        
        for topic_idx, topic in enumerate(lda.components_):
            # Sort weights descending
            top_word_indices = topic.argsort()[::-1][:words_per_topic]
            top_words = []
            
            # Normalize weights for presentation
            total_weight = sum(topic[i] for i in top_word_indices) or 1.0
            for i in top_word_indices:
                top_words.append({
                    "word": feature_names[i],
                    "weight": round(topic[i] / total_weight, 4)
                })
                
            topics.append(TopicResult(
                topic_id=topic_idx + 1,
                top_words=top_words
            ))
            
        return topics

    def _extract_numpy_lsa(self, sentences: List[str], stopwords: Set[str], num_topics: int, words_per_topic: int) -> List[TopicResult]:
        """Custom Latent Semantic Analysis (LSA) using NumPy SVD on a TF-IDF matrix."""
        # Preprocess sentences to token lists
        docs_tokens = []
        for sent in sentences:
            tokens = re.findall(r'\b[a-z]{3,}\b', sent.lower())
            filtered = [t for t in tokens if t not in stopwords and not t.isdigit()]
            if filtered:
                docs_tokens.append(filtered)
                
        if len(docs_tokens) < 2:
            return []
            
        # Build vocabulary
        all_words = [w for doc in docs_tokens for w in doc]
        vocab = sorted(list(set(all_words)))
        
        if len(vocab) < words_per_topic:
            return []
            
        vocab_idx = {word: i for i, word in enumerate(vocab)}
        
        # Build term-sentence (TF-IDF) matrix
        # Matrix size: (len(vocab), len(docs_tokens))
        num_docs = len(docs_tokens)
        num_terms = len(vocab)
        A = np.zeros((num_terms, num_docs))
        
        # Calculate DF
        df = Counter()
        for doc in docs_tokens:
            for term in set(doc):
                df[term] += 1
                
        # Fill TF-IDF matrix
        for j, doc in enumerate(docs_tokens):
            doc_len = len(doc)
            tf_counts = Counter(doc)
            for term, count in tf_counts.items():
                i = vocab_idx[term]
                tf = count / doc_len
                idf = math.log((1 + num_docs) / (1 + df[term])) + 1
                A[i, j] = tf * idf
                
        # Perform Singular Value Decomposition
        # A = U * S * Vt
        # U is (num_terms, num_docs), we only care about first num_topics columns
        U, S, Vt = np.linalg.svd(A, full_matrices=False)
        
        topics = []
        # Safely cap num_topics if there are fewer components/documents than requested
        actual_num_topics = min(num_topics, U.shape[1], S.shape[0])
        
        for k in range(actual_num_topics):
            # Get the terms sorted by their absolute weight in the k-th singular vector
            term_weights = U[:, k]
            # SVD components can be negative, so we use absolute values for sorting significance
            sorted_indices = np.argsort(np.abs(term_weights))[::-1][:words_per_topic]
            
            top_words = []
            total_weight = sum(np.abs(term_weights[i]) for i in sorted_indices) or 1.0
            
            for idx in sorted_indices:
                top_words.append({
                    "word": vocab[idx],
                    "weight": round(float(np.abs(term_weights[idx]) / total_weight), 4)
                })
                
            topics.append(TopicResult(
                topic_id=k + 1,
                top_words=top_words
            ))
            
        return topics
