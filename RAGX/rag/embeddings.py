"""
Embedding service for generating and managing document embeddings.
"""

from typing import List, Dict, Optional
import hashlib
import json
import os
from pathlib import Path

from sentence_transformers import SentenceTransformer
import numpy as np

from configs.settings import settings
from utils.logger import embedding_logger


class EmbeddingService:
    """Handles embedding generation with caching support."""
    
    def __init__(
        self,
        model_name: str = settings.embedding_model,
        cache_enabled: bool = settings.embedding_cache_enabled,
        cache_dir: str = "./embeddings_cache"
    ):
        """
        Initialize embedding service.
        
        Args:
            model_name: Name of the embedding model
            cache_enabled: Whether to cache embeddings
            cache_dir: Directory to store cache
        """
        self.model_name = model_name
        self.cache_enabled = cache_enabled
        self.cache_dir = cache_dir
        self.logger = embedding_logger
        
        # Create cache directory
        if cache_enabled:
            Path(cache_dir).mkdir(parents=True, exist_ok=True)
        
        # Load model
        try:
            self.model = SentenceTransformer(model_name)
            self.embedding_dim = self.model.get_sentence_embedding_dimension()
            self.logger.info(f"Loaded embedding model: {model_name}")
            self.logger.info(f"Embedding dimension: {self.embedding_dim}")
        except Exception as e:
            self.logger.error(f"Failed to load embedding model: {str(e)}")
            raise
    
    def embed(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        # Check cache
        if self.cache_enabled:
            cached = self._get_from_cache(text)
            if cached is not None:
                self.logger.debug("Cache hit for embedding")
                return cached
        
        # Generate embedding
        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            
            # Save to cache
            if self.cache_enabled:
                self._save_to_cache(text, embedding)
            
            return embedding
            
        except Exception as e:
            self.logger.error(f"Error generating embedding: {str(e)}")
            raise
    
    def embed_batch(self, texts: List[str], batch_size: int = 32) -> List[np.ndarray]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            batch_size: Batch size for processing
            
        Returns:
            List of embedding vectors
        """
        embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            # Check cache for each text
            batch_embeddings = []
            batch_indices = []
            
            for idx, text in enumerate(batch):
                if self.cache_enabled:
                    cached = self._get_from_cache(text)
                    if cached is not None:
                        batch_embeddings.append(cached)
                        continue
                batch_indices.append(idx)
            
            # Generate embeddings for uncached texts
            if batch_indices:
                uncached_texts = [batch[i] for i in batch_indices]
                
                try:
                    new_embeddings = self.model.encode(
                        uncached_texts,
                        convert_to_numpy=True,
                        show_progress_bar=False
                    )
                    
                    # Insert new embeddings in correct positions
                    for idx, embedding in zip(batch_indices, new_embeddings):
                        batch_embeddings.insert(idx, embedding)
                        
                        # Cache
                        if self.cache_enabled:
                            self._save_to_cache(batch[idx], embedding)
                    
                except Exception as e:
                    self.logger.error(f"Error generating batch embeddings: {str(e)}")
                    raise
            
            embeddings.extend(batch_embeddings)
        
        self.logger.info(f"Generated embeddings for {len(texts)} texts")
        return embeddings
    
    def _get_cache_key(self, text: str) -> str:
        """Generate cache key from text."""
        return hashlib.md5(text.encode()).hexdigest()
    
    def _get_from_cache(self, text: str) -> Optional[np.ndarray]:
        """Retrieve embedding from cache."""
        try:
            cache_key = self._get_cache_key(text)
            cache_file = os.path.join(self.cache_dir, f"{cache_key}.json")
            
            if os.path.exists(cache_file):
                with open(cache_file, 'r') as f:
                    data = json.load(f)
                    return np.array(data['embedding'])
            
            return None
            
        except Exception as e:
            self.logger.debug(f"Cache retrieval error: {str(e)}")
            return None
    
    def _save_to_cache(self, text: str, embedding: np.ndarray) -> None:
        """Save embedding to cache."""
        try:
            cache_key = self._get_cache_key(text)
            cache_file = os.path.join(self.cache_dir, f"{cache_key}.json")
            
            data = {
                'text': text,
                'embedding': embedding.tolist(),
                'model': self.model_name
            }
            
            with open(cache_file, 'w') as f:
                json.dump(data, f)
                
        except Exception as e:
            self.logger.warning(f"Cache save error: {str(e)}")
    
    def clear_cache(self) -> None:
        """Clear all cached embeddings."""
        try:
            for file in Path(self.cache_dir).glob("*.json"):
                file.unlink()
            self.logger.info("Embedding cache cleared")
        except Exception as e:
            self.logger.error(f"Error clearing cache: {str(e)}")
    
    def get_embedding_info(self) -> Dict:
        """Get information about the embedding service."""
        return {
            "model_name": self.model_name,
            "embedding_dimension": self.embedding_dim,
            "cache_enabled": self.cache_enabled,
            "cache_dir": self.cache_dir if self.cache_enabled else None
        }
