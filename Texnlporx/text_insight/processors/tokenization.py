"""
Tokenization processor for the Texnlporx NLP system.
"""

import re
from typing import Dict, Any, List, Tuple
from text_insight.core.processor import BaseProcessor
from text_insight.models import AnalysisResult
from text_insight.config import NLPConfig
from text_insight.utils.nltk_helper import ensure_nltk_resource

class TokenizationProcessor(BaseProcessor):
    """Handles tokenization, stemming, lemmatization, POS tagging, and n-grams."""
    
    def __init__(self, config: NLPConfig):
        self.config = config
        # Default stopwords fallback matching the original project
        self.default_stopwords = {
            'a', 'an', 'the', 'and', 'or', 'but', 'if', 'then', 'else', 
            'when', 'up', 'so', 'too', 'very', 'just', 'with', 'for', 
            'at', 'of', 'on', 'in', 'to', 'from', 'by', 'about', 'as'
        }
        
    def process(self, text: str, context: Dict[str, Any], result: AnalysisResult) -> None:
        """
        Tokenize and extract morphological features from text.
        
        Args:
            text: Raw input text.
            context: Shared context dictionary.
            result: AnalysisResult object updated with token features.
        """
        cleaned_text = result.cleaned_text or text.lower()
        
        # 1. Word Tokenization
        tokens: List[str] = []
        if ensure_nltk_resource('punkt'):
            import nltk
            try:
                tokens = nltk.word_tokenize(cleaned_text)
            except Exception:
                tokens = self._fallback_word_tokenize(cleaned_text)
        else:
            tokens = self._fallback_word_tokenize(cleaned_text)
            
        result.tokens = [t for t in tokens if t.strip()]
        context['tokens'] = result.tokens
        
        # 2. Stopwords Filtering
        stopwords = self.default_stopwords
        if ensure_nltk_resource('stopwords'):
            import nltk
            try:
                from nltk.corpus import stopwords as nltk_stopwords
                stopwords = set(nltk_stopwords.words('english')).union(self.default_stopwords)
            except Exception:
                pass
        
        # Filter tokens (keep copy of words without stopwords for stats/keywords)
        filtered_words = [w for w in result.tokens if w.lower() not in stopwords and re.match(r'^\w+$', w)]
        context['filtered_words'] = filtered_words
        
        # 3. Stemming
        stems: List[str] = []
        try:
            import nltk
            from nltk.stem import PorterStemmer
            stemmer = PorterStemmer()
            stems = [stemmer.stem(t) for t in result.tokens]
        except Exception:
            stems = [self._fallback_stem(t) for t in result.tokens]
        result.stems = stems
        context['stems'] = result.stems
        
        # 4. Lemmatization
        lemmas: List[str] = []
        if ensure_nltk_resource('wordnet') and ensure_nltk_resource('omw-1.4'):
            try:
                import nltk
                from nltk.stem import WordNetLemmatizer
                lemmatizer = WordNetLemmatizer()
                lemmas = [lemmatizer.lemmatize(t) for t in result.tokens]
            except Exception:
                lemmas = result.tokens[:]
        else:
            lemmas = result.tokens[:]
        result.lemmas = lemmas
        context['lemmas'] = result.lemmas
        
        # 5. Part-of-Speech Tagging
        pos_tags: List[Tuple[str, str]] = []
        if ensure_nltk_resource('averaged_perceptron_tagger'):
            try:
                import nltk
                # In case NLTK uses averaged_perceptron_tagger_eng in 3.9
                try:
                    ensure_nltk_resource('averaged_perceptron_tagger_eng')
                except Exception:
                    pass
                pos_tags = nltk.pos_tag(result.tokens)
            except Exception:
                pos_tags = self._fallback_pos_tag(result.tokens)
        else:
            pos_tags = self._fallback_pos_tag(result.tokens)
        result.pos_tags = pos_tags
        context['pos_tags'] = result.pos_tags
        
        # 6. N-gram Extraction
        ngrams_dict: Dict[str, List[str]] = {}
        for n in self.config.ngram_sizes:
            label = {1: "unigrams", 2: "bigrams", 3: "trigrams"}.get(n, f"{n}-grams")
            ngrams_dict[label] = self._generate_ngrams(result.tokens, n)
            
        result.ngrams = ngrams_dict
        context['ngrams'] = result.ngrams

    def _fallback_word_tokenize(self, text: str) -> List[str]:
        """Simple word boundary tokenization using regular expressions."""
        return re.findall(r'\b\w+\b', text)
        
    def _fallback_stem(self, word: str) -> str:
        """Rule-based suffix stripping for basic stemming fallback."""
        w = word.lower()
        if len(w) <= 3:
            return w
        # Basic plural/progressive removal
        if w.endswith('sses'):
            return w[:-2]
        if w.endswith('ies'):
            return w[:-3] + 'i'
        if w.endswith('ss'):
            return w
        if w.endswith('s') and not w.endswith('us') and not w.endswith('is'):
            return w[:-1]
        if w.endswith('eed'):
            return w[:-1]
        if w.endswith('ing'):
            return w[:-3]
        if w.endswith('edly'):
            return w[:-4]
        if w.endswith('ed'):
            return w[:-2]
        return w
        
    def _fallback_pos_tag(self, tokens: List[str]) -> List[Tuple[str, str]]:
        """Simple dictionary and rule-based POS tagging fallback."""
        common_tags = {
            'the': 'DT', 'a': 'DT', 'an': 'DT',
            'is': 'VBZ', 'are': 'VBP', 'was': 'VBD', 'were': 'VBD', 'be': 'VB', 'been': 'VBN', 'being': 'VBG',
            'have': 'VBP', 'has': 'VBZ', 'had': 'VBD',
            'i': 'PRP', 'you': 'PRP', 'he': 'PRP', 'she': 'PRP', 'it': 'PRP', 'we': 'PRP', 'they': 'PRP',
            'and': 'CC', 'but': 'CC', 'or': 'CC',
            'in': 'IN', 'on': 'IN', 'at': 'IN', 'to': 'TO', 'for': 'IN', 'of': 'IN', 'with': 'IN', 'by': 'IN'
        }
        tagged = []
        for token in tokens:
            lower = token.lower()
            if lower in common_tags:
                tagged.append((token, common_tags[lower]))
            elif lower.endswith('ly'):
                tagged.append((token, 'RB'))
            elif lower.endswith('ing'):
                tagged.append((token, 'VBG'))
            elif lower.endswith('ed'):
                tagged.append((token, 'VBD'))
            elif lower.endswith('s') and len(lower) > 3:
                tagged.append((token, 'NNS'))
            else:
                tagged.append((token, 'NN'))
        return tagged
        
    def _generate_ngrams(self, tokens: List[str], n: int) -> List[str]:
        """Generate contiguous sequence of n items from a list of tokens."""
        ngrams_list = []
        for i in range(len(tokens) - n + 1):
            ngram = " ".join(tokens[i:i+n])
            ngrams_list.append(ngram)
        return ngrams_list
