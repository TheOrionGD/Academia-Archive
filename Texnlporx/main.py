"""
CLI wrapper script for TextAnalyzer.
Maintains 100% backwards-compatibility with the original script interface,
while using the modular, high-grade text_insight package under the hood.
"""

import re
from typing import Dict, Any, Tuple, List
from text_insight import analyze_text, NLPConfig

class TextAnalyzer:
    """Backwards-compatible wrapper class for Texnlporx NLP system."""
    
    def __init__(self):
        self.config = NLPConfig()
        
        # Preserve original attributes for safety/compatibility
        self.stopwords = {
            'a', 'an', 'the', 'and', 'or', 'but', 'if', 'then', 'else', 
            'when', 'up', 'so', 'too', 'very', 'just', 'with', 'for', 
            'at', 'of', 'on', 'in', 'to', 'from', 'by', 'about', 'as'
        }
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

    def clean_text(self, text: str) -> str:
        """Original clean_text method, powered by the text_insight cleaning processor."""
        from text_insight.processors.cleaning import CleaningProcessor
        from text_insight.models import AnalysisResult
        
        processor = CleaningProcessor(self.config)
        result = AnalysisResult(raw_text=text, cleaned_text="")
        processor.process(text, {}, result)
        return result.cleaned_text

    def extract_data(self, text: str) -> Tuple[List[str], List[str]]:
        """Original extract_data method, powered by the text_insight processors."""
        from text_insight.processors.syntax import SyntaxProcessor
        from text_insight.processors.tokenization import TokenizationProcessor
        from text_insight.models import AnalysisResult
        
        result = AnalysisResult(raw_text=text, cleaned_text=text)
        
        # Extract sentences
        syntax_proc = SyntaxProcessor(self.config)
        syntax_proc.process(text, {}, result)
        
        # Extract words (filtering stopwords)
        token_proc = TokenizationProcessor(self.config)
        context: Dict[str, Any] = {}
        token_proc.process(text, context, result)
        
        filtered_words = context.get('filtered_words', [])
        return result.sentences, filtered_words

    def sentiment_analysis(self, text: str) -> Tuple[float, float]:
        """Original sentiment_analysis method, powered by text_insight sentiment processor."""
        from text_insight.processors.sentiment import SentimentProcessor
        from text_insight.models import AnalysisResult
        
        processor = SentimentProcessor(self.config)
        result = AnalysisResult(raw_text=text, cleaned_text=text)
        processor.process(text, {}, result)
        
        return result.sentiment.polarity, result.sentiment.subjectivity

    def keyword_identification(self, text: str, num_keywords: int = 10) -> List[str]:
        """Original keyword_identification method, powered by text_insight keyword processor."""
        from text_insight.processors.keywords import KeywordProcessor
        from text_insight.models import AnalysisResult
        
        # Configure keyword search
        old_limit = self.config.num_keywords
        old_strategy = self.config.keyword_strategy
        
        self.config.num_keywords = num_keywords
        self.config.keyword_strategy = "frequency"  # Match original frequency-based logic
        
        # Tokenize and filter
        words = re.findall(r'\b\w+\b', text.lower())
        filtered_words = [w for w in words if w not in self.stopwords]
        
        processor = KeywordProcessor(self.config)
        result = AnalysisResult(raw_text=text, cleaned_text=text)
        result.sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        context = {'filtered_words': filtered_words}
        processor.process(text, context, result)
        
        # Reset config
        self.config.num_keywords = old_limit
        self.config.keyword_strategy = old_strategy
        
        return result.keywords

    def analyze_text(self, text: str) -> Dict[str, Any]:
        """Original analyze_text method, returns compatible dictionary format plus full metadata."""
        # Execute the modern modular pipeline
        res = analyze_text(text)
        
        # Map back to legacy keys for 100% CLI compatibility
        filtered_words = [
            w for w in res.tokens 
            if w.lower() not in self.stopwords and re.match(r'^\w+$', w)
        ]
        
        return {
            "sentences": res.sentences,
            "words": filtered_words,
            "polarity": res.sentiment.polarity,
            "subjectivity": res.sentiment.subjectivity,
            "keywords": res.keywords,
            # Expose the full, modern AnalysisResult dict for newer consumers
            "full_result": res.to_dict()
        }

def main():
    print('----- TEXT ANALYZER -----')
    text_analyzer = TextAnalyzer()
    user_input = input("Enter the text to analyze: ")
    if not user_input.strip():
        print("Empty input. Exiting.")
        return
        
    analysis_result = text_analyzer.analyze_text(user_input)
    full = analysis_result['full_result']
    
    print("\nDetected Language:", full['language'])
    
    print("\nExtracted Sentences:")
    for i, sentence in enumerate(analysis_result['sentences'], 1):
        print(f"{i}. {sentence}")
        
    print("\nTokens Count:", len(full['tokens']))
    print("Lemmas (First 10):", full['lemmas'][:10])
    
    print("\nPart-of-Speech Tags (First 10):")
    # Cast to tuple representation for clean printing
    print("  ", [tuple(tag) for tag in full['pos_tags'][:10]])
    
    print("\nNamed Entities:")
    if not full['entities']:
        print("  None detected.")
    else:
        for ent in full['entities']:
            print(f"  - [{ent['label']}] {ent['text']} (Chars {ent['start_char']}-{ent['end_char']})")
        
    print("\nSentiment Analysis:")
    sent = full['sentiment']
    print(f"  Polarity: {sent['polarity']:.3f}")
    print(f"  Subjectivity: {sent['subjectivity']:.3f}")
    print(f"  Label: {sent['label'].upper()}")
    print(f"  Confidence: {sent['confidence']:.3f}")
    
    print("\nIdentified Keywords (TF-IDF - default):")
    print("  ", analysis_result['keywords'])
    
    print("\nReadability:")
    read = full['readability']
    if read:
        print(f"  Flesch Reading Ease: {read['flesch_reading_ease']} ({read['reading_ease_description']})")
        print(f"  Flesch-Kincaid Grade: {read['flesch_kincaid_grade']}")
    else:
        print("  N/A")
        
    print("\nExtractive Summary:")
    print(f"  {full['summary']}")
    
    print("\nDiscovered Topics:")
    if not full['topics']:
        print("  None discovered.")
    else:
        for topic in full['topics']:
            words = ", ".join([f"{w['word']} ({w['weight']})" for w in topic['top_words']])
            print(f"  Topic #{topic['topic_id']}: {words}")
            
    print("\nText Statistics:")
    stats = full['statistics']
    if stats:
        print(f"  Characters: {stats['character_count']}")
        print(f"  Words: {stats['word_count']}")
        print(f"  Unique Words: {stats['unique_word_count']}")
        print(f"  Vocabulary Richness: {stats['vocabulary_richness']:.4f}")
        print(f"  Estimated Reading Time: {stats['reading_time_minutes']:.2f} min")
    else:
        print("  N/A")

if __name__ == "__main__":
    main()
