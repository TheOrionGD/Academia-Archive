"""
Simple LRU Cache for the Texnlporx NLP system.
"""

from collections import OrderedDict
from typing import Any, Optional
import threading

class InMemoryCache:
    """Thread-safe In-Memory Least-Recently-Used (LRU) Cache."""
    
    def __init__(self, maxsize: int = 128):
        self.maxsize = maxsize
        self.cache: OrderedDict[str, Any] = OrderedDict()
        self.lock = threading.Lock()
        
    def get(self, key: str) -> Optional[Any]:
        """Retrieve a cached value, marking it as most recently used."""
        with self.lock:
            if key not in self.cache:
                return None
            self.cache.move_to_end(key)
            return self.cache[key]
        
    def set(self, key: str, value: Any) -> None:
        """Cache a value, evicting the oldest items if maxsize is exceeded."""
        with self.lock:
            if key in self.cache:
                self.cache.move_to_end(key)
            self.cache[key] = value
            if len(self.cache) > self.maxsize:
                self.cache.popitem(last=False)
            
    def clear(self) -> None:
        """Clear all cached entries."""
        with self.lock:
            self.cache.clear()
