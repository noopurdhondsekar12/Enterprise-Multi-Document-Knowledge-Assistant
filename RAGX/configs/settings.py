"""
Configuration settings for RAGX application.
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Ollama Configuration
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama2"
    ollama_embedding_model: str = "llama2"
    
    # Embedding Configuration
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    embedding_batch_size: int = 32
    embedding_cache_enabled: bool = True
    
    # Reranker Configuration
    reranker_model: str = "BAAI/bge-reranker-base"
    
    # Chunking Configuration
    chunk_size: int = 800
    chunk_overlap: int = 200
    
    # Retrieval Configuration
    top_k_retrieval: int = 20
    top_k_reranked: int = 5
    semantic_weight: float = 0.6
    keyword_weight: float = 0.4
    
    # ChromaDB Configuration
    chromadb_path: str = "./chroma_db"
    chromadb_persist: bool = True
    
    # Directories
    uploaded_docs_dir: str = "./uploaded_docs"
    chat_history_dir: str = "./chat_history"
    log_dir: str = "./logs"
    
    # FastAPI Configuration
    api_port: int = 8000
    api_host: str = "0.0.0.0"
    
    # Logging
    log_level: str = "INFO"
    
    # Redis (Optional)
    redis_url: Optional[str] = None
    redis_enabled: bool = False
    
    # JWT (Optional)
    jwt_secret_key: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    
    # Environment
    environment: str = "development"
    debug: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **data):
        super().__init__(**data)
        # Create directories if they don't exist
        for directory in [
            self.uploaded_docs_dir,
            self.chat_history_dir,
            self.log_dir,
            self.chromadb_path
        ]:
            os.makedirs(directory, exist_ok=True)


# Global settings instance
settings = Settings()
