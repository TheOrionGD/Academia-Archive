import math
from collections import Counter
import logging

logger = logging.getLogger(__name__)

try:
    from sentence_transformers import SentenceTransformer  # type: ignore
except ImportError:
    SentenceTransformer = None

try:
    from scipy.spatial.distance import cosine as scipy_cosine
except ImportError:
    scipy_cosine = None


def _fallback_cosine(vec_a: dict, vec_b: dict) -> float:
    """Computes cosine distance between two sparse frequency vectors."""
    all_keys = set(vec_a.keys()).union(set(vec_b.keys()))
    if not all_keys:
        return 0.0
    dot = sum(vec_a.get(k, 0.0) * vec_b.get(k, 0.0) for k in all_keys)
    norm_a = math.sqrt(sum(v * v for v in vec_a.values()))
    norm_b = math.sqrt(sum(v * v for v in vec_b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 1.0
    similarity = dot / (norm_a * norm_b)
    return float(max(0.0, min(1.0, 1.0 - similarity)))


def _to_char_ngram_vector(text: str, n: int = 3) -> dict:
    """Converts text into normalized n-gram frequency vector."""
    if not text:
        return {}
    clean_text = text.lower()
    ngrams = [clean_text[i:i+n] for i in range(len(clean_text) - n + 1)] if len(clean_text) >= n else [clean_text]
    counts = Counter(ngrams)
    total = sum(counts.values()) or 1.0
    return {k: v / total for k, v in counts.items()}


class TelemetryScanner:
    """
    Behavioral SIEM: Evaluates Shannon entropy and Semantic Drift.
    """
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        self.model_name = model_name
        self.model = None
        self._model_load_failed = False
        self.baseline_embeddings = {}
        self.baseline_texts = {}

    def _load_model(self):
        if self.model is None and not self._model_load_failed and SentenceTransformer is not None:
            try:
                # Try cached local model first to prevent network hang
                self.model = SentenceTransformer(self.model_name, local_files_only=True)
            except Exception:
                try:
                    self.model = SentenceTransformer(self.model_name)
                except Exception as e:
                    logger.warning(f"[TelemetryScanner] SentenceTransformer unavailable ({e}), using fast n-gram vectorizer.")
                    self._model_load_failed = True

    def calculate_entropy(self, payload: str) -> float:
        """
        Calculates Shannon entropy of the character distribution in the payload.
        High entropy often indicates obfuscation (base64, hex encoding, etc.).
        """
        if not payload:
            return 0.0
            
        freqs = Counter(payload)
        length = len(payload)
        
        entropy = 0.0
        for count in freqs.values():
            p_x = count / length
            entropy += - p_x * math.log2(p_x)
            
        return entropy

    def register_baseline(self, agent_id: str, system_prompt: str):
        self.baseline_texts[agent_id] = system_prompt
        self.baseline_embeddings[agent_id] = _to_char_ngram_vector(system_prompt)
        # Attempt transformer embedding if model is already loaded or can be loaded quickly
        if self.model is not None:
            try:
                self.baseline_embeddings[agent_id] = self.model.encode(system_prompt)
            except Exception:
                pass

    def calculate_semantic_drift(self, agent_id: str, payload: str) -> float:
        """
        Calculates cosine distance (drift) between payload and the agent's baseline intent.
        Distance > 0.5 usually means significant semantic deviation.
        """
        if agent_id not in self.baseline_embeddings:
            return 1.0
            
        baseline = self.baseline_embeddings[agent_id]
        
        self._load_model()
        if self.model is not None and not isinstance(baseline, dict):
            try:
                payload_embedding = self.model.encode(payload)
                if scipy_cosine is not None:
                    distance = scipy_cosine(baseline, payload_embedding)
                    return float(distance)
            except Exception as e:
                logger.warning(f"[TelemetryScanner] Cosine distance computation failed: {e}")
                
        # Fallback to n-gram vector cosine distance
        base_vec = baseline if isinstance(baseline, dict) else _to_char_ngram_vector(self.baseline_texts.get(agent_id, ""))
        payload_vec = _to_char_ngram_vector(payload)
        return _fallback_cosine(base_vec, payload_vec)
