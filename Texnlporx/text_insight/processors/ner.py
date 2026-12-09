"""
Named Entity Recognition (NER) processor for the Texnlporx NLP system.
"""

import re
from typing import Dict, Any, List, Tuple
from text_insight.core.processor import BaseProcessor
from text_insight.models import AnalysisResult, EntityResult
from text_insight.config import NLPConfig
from text_insight.utils.nltk_helper import ensure_nltk_resource

class NERProcessor(BaseProcessor):
    """Extracts named entities like Persons, Places, Orgs, Dates, Emails, URLs, and Currency."""
    
    def __init__(self, config: NLPConfig):
        self.config = config
        
    def process(self, text: str, context: Dict[str, Any], result: AnalysisResult) -> None:
        """
        Extract named entities from the text.
        
        Args:
            text: Raw input text.
            context: Shared context dictionary.
            result: AnalysisResult object updated with entities.
        """
        entities: List[EntityResult] = []
        pos_tags = context.get('pos_tags', [])
        
        # 1. Try NLTK ne_chunk (requires maxent_ne_chunker and words)
        nltk_success = False
        if pos_tags and ensure_nltk_resource('maxent_ne_chunker') and ensure_nltk_resource('words'):
            try:
                import nltk
                chunked = nltk.ne_chunk(pos_tags)
                entities.extend(self._parse_nltk_tree(chunked, text))
                nltk_success = True
            except Exception:
                pass
                
        # 2. Fallback to Proper Noun Chunks if NLTK ne_chunk fails or wasn't run
        if not nltk_success and pos_tags:
            entities.extend(self._extract_pos_proper_nouns(pos_tags, text))
            
        # 3. Add Regex-based structured entities (Email, URL, Money, Dates)
        entities.extend(self._extract_regex_entities(text))
        
        # Remove duplicate spans, prioritizing longer spans
        unique_entities = self._deduplicate_entities(entities)
        
        result.entities = unique_entities
        context['entities'] = result.entities

    def _parse_nltk_tree(self, tree: Any, raw_text: str) -> List[EntityResult]:
        """Convert NLTK Tree structure into EntityResult models with character offsets."""
        import nltk
        entities = []
        current_idx = 0
        
        for child in tree:
            if isinstance(child, nltk.Tree):
                # An entity node, e.g., (PERSON John/NNP Smith/NNP)
                label = child.label()
                entity_text = " ".join([token for token, pos in child.leaves()])
                
                # Find offsets
                start, end = self._find_offsets(raw_text, entity_text, current_idx)
                if start != 0 or end != 0:
                    entities.append(EntityResult(
                        text=entity_text,
                        label=label,
                        start_char=start,
                        end_char=end
                    ))
                    current_idx = end
            else:
                # A leaf node, update search index
                token, pos = child
                idx = raw_text.find(token, current_idx)
                if idx != -1:
                    current_idx = idx + len(token)
                    
        return entities
        
    def _extract_pos_proper_nouns(self, pos_tags: List[Tuple[str, str]], raw_text: str) -> List[EntityResult]:
        """Group consecutive proper nouns (NNP/NNPS) into single proper noun entities."""
        entities = []
        current_chunk = []
        current_idx = 0
        
        for token, pos in pos_tags:
            if pos in ('NNP', 'NNPS'):
                current_chunk.append(token)
            else:
                if current_chunk:
                    entity_text = " ".join(current_chunk)
                    start, end = self._find_offsets(raw_text, entity_text, current_idx)
                    if start != 0 or end != 0:
                        entities.append(EntityResult(
                            text=entity_text,
                            label="PROPER_NOUN",
                            start_char=start,
                            end_char=end
                        ))
                        current_idx = end
                    current_chunk = []
                    
        # Grab final chunk if any
        if current_chunk:
            entity_text = " ".join(current_chunk)
            start, end = self._find_offsets(raw_text, entity_text, current_idx)
            if start != 0 or end != 0:
                entities.append(EntityResult(
                    text=entity_text,
                    label="PROPER_NOUN",
                    start_char=start,
                    end_char=end
                ))
        return entities
        
    def _extract_regex_entities(self, text: str) -> List[EntityResult]:
        """Extract structural/lexical entities like email, URL, phone numbers, and money using regex."""
        entities = []
        
        patterns = {
            "EMAIL": r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b',
            "URL": r'\bhttps?://[a-zA-Z0-9.-]+(?:\.[a-zA-Z]{2,})+(?:/[^\s]*)?\b',
            "MONEY": r'[\$\€\£\¥]\s?\d+(?:,\d{3})*(?:\.\d{2})?\b',
            "DATE": r'\b(?:\d{1,2}[-/]\d{1,2}[-/]\d{2,4})|(?:\d{4}[-/]\d{1,2}[-/]\d{1,2})|(?:\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2}(?:st|nd|rd|th)?,? \d{4})\b'
        }
        
        for label, pattern in patterns.items():
            for match in re.finditer(pattern, text, re.IGNORECASE):
                entities.append(EntityResult(
                    text=match.group(),
                    label=label,
                    start_char=match.start(),
                    end_char=match.end()
                ))
                
        return entities
        
    def _find_offsets(self, text: str, substring: str, start_search: int) -> Tuple[int, int]:
        """Find the start and end indices of a substring starting from start_search."""
        # Find exact case match
        idx = text.find(substring, start_search)
        if idx != -1:
            return idx, idx + len(substring)
            
        # Case insensitive fallback
        idx = text.lower().find(substring.lower(), start_search)
        if idx != -1:
            return idx, idx + len(substring)
            
        return 0, 0
        
    def _deduplicate_entities(self, entities: List[EntityResult]) -> List[EntityResult]:
        """Deduplicate overlapping entities by keeping the longest span or more specific tags."""
        # Sort by start offset ascending, and length descending
        sorted_ents = sorted(entities, key=lambda x: (x.start_char, -(x.end_char - x.start_char)))
        unique = []
        
        for ent in sorted_ents:
            # Check if this overlaps with any already kept entity
            overlap = False
            for kept in unique:
                # Standard interval overlap check: max(start1, start2) < min(end1, end2)
                if max(ent.start_char, kept.start_char) < min(ent.end_char, kept.end_char):
                    overlap = True
                    break
            if not overlap:
                unique.append(ent)
                
        return unique
