import logging
import hashlib
import json
import os
from typing import List, Optional
from pathlib import Path

class CacheService:
    """File-based cache for embeddings to avoid redundant computations"""
    
    def __init__(self, cache_dir: Optional[str] = None):
        self.logger = logging.getLogger(__name__)
        
        # Use config if available, otherwise use default
        if cache_dir is None:
            try:
                from flask import current_app
                cache_dir = current_app.config.get('CACHE_DIR', './cache/embeddings')
            except (RuntimeError, ImportError):
                # Not in Flask context, use default
                cache_dir = './cache/embeddings'
        
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.logger.info(f"Embedding cache initialized at {cache_dir}")
    
    def _get_cache_key(self, text: str) -> str:
        """Generate a unique cache key for text"""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()
    
    def _get_cache_path(self, cache_key: str) -> Path:
        """Get file path for cache key"""
        return self.cache_dir / f"{cache_key}.json"
    
    def get(self, text: str) -> Optional[List[float]]:
        """
        Retrieve cached embedding for text
        
        Args:
            text: Input text
            
        Returns:
            Cached embedding or None if not found
        """
        try:
            cache_key = self._get_cache_key(text)
            cache_path = self._get_cache_path(cache_key)
            
            if cache_path.exists():
                with open(cache_path, 'r') as f:
                    data = json.load(f)
                    self.logger.debug(f"Cache hit for text of length {len(text)}")
                    return data['embedding']
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error retrieving from cache: {str(e)}")
            return None
    
    def set(self, text: str, embedding: List[float]) -> bool:
        """
        Store embedding in cache
        
        Args:
            text: Input text
            embedding: Generated embedding
            
        Returns:
            True if successfully cached
        """
        try:
            cache_key = self._get_cache_key(text)
            cache_path = self._get_cache_path(cache_key)
            
            data = {
                'text_length': len(text),
                'embedding': embedding
            }
            
            with open(cache_path, 'w') as f:
                json.dump(data, f)
            
            self.logger.debug(f"Cached embedding for text of length {len(text)}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error storing in cache: {str(e)}")
            return False
    
    def clear(self) -> int:
        """
        Clear all cached embeddings
        
        Returns:
            Number of cache files deleted
        """
        try:
            count = 0
            for cache_file in self.cache_dir.glob("*.json"):
                cache_file.unlink()
                count += 1
            
            self.logger.info(f"Cleared {count} cached embeddings")
            return count
            
        except Exception as e:
            self.logger.error(f"Error clearing cache: {str(e)}")
            return 0
    
    def get_cache_stats(self) -> dict:
        """Get statistics about the cache"""
        try:
            cache_files = list(self.cache_dir.glob("*.json"))
            total_size = sum(f.stat().st_size for f in cache_files)
            
            return {
                'total_cached': len(cache_files),
                'cache_size_mb': round(total_size / (1024 * 1024), 2),
                'cache_dir': str(self.cache_dir)
            }
            
        except Exception as e:
            self.logger.error(f"Error getting cache stats: {str(e)}")
            return {'total_cached': 0, 'cache_size_mb': 0}

# Alias for backward compatibility
EmbeddingCache = CacheService
