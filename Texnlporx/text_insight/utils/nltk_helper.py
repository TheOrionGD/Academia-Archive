"""
NLTK resource management helper for the Texnlporx NLP system.
"""

import nltk
import logging

logger = logging.getLogger("text_insight.nltk_helper")

# Keep track of successfully loaded/downloaded resources in the session
_DOWNLOADED_RESOURCES = set()

def ensure_nltk_resource(resource_id: str) -> bool:
    """
    Ensure that a specific NLTK resource is available locally.
    Downloads it programmatically if it is missing.
    
    Args:
        resource_id: The NLTK resource identifier (e.g., 'punkt', 'wordnet').
        
    Returns:
        True if the resource is available, False otherwise.
    """
    if resource_id in _DOWNLOADED_RESOURCES:
        return True
        
    # Mapping of NLTK resource identifiers to their lookup paths
    paths = {
        'punkt': 'tokenizers/punkt',
        'wordnet': 'corpora/wordnet.zip',
        'omw-1.4': 'corpora/omw-1.4.zip',
        'averaged_perceptron_tagger': 'taggers/averaged_perceptron_tagger.zip',
        'vader_lexicon': 'sentiment/vader_lexicon.zip',
        'stopwords': 'corpora/stopwords.zip'
    }
    
    # Check if already installed
    lookup_path = paths.get(resource_id)
    if lookup_path:
        try:
            nltk.data.find(lookup_path)
            _DOWNLOADED_RESOURCES.add(resource_id)
            return True
        except Exception:
            pass  # Resource is corrupt or needs to be downloaded / updated

            
    # Try downloading the resource
    try:
        logger.info("Downloading NLTK resource: %s", resource_id)
        # For NLTK 3.9, 'punkt' might require downloading 'punkt_tab' as well
        # let's download both or handle gracefully.
        nltk.download(resource_id, quiet=True)
        
        # Also download punkt_tab if downloading punkt, since newer NLTK splits them
        if resource_id == 'punkt':
            try:
                nltk.download('punkt_tab', quiet=True)
            except Exception:
                pass
        
        _DOWNLOADED_RESOURCES.add(resource_id)
        return True
    except Exception as e:
        logger.warning("Failed to download NLTK resource '%s': %s", resource_id, str(e))
        return False
