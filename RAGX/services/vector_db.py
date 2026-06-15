"""
ChromaDB vector database wrapper and management.
"""

from typing import List, Dict, Optional
import os

import chromadb
from chromadb.config import Settings as ChromaSettings

from configs.settings import settings
from utils.logger import embedding_logger


class VectorStore:
    """ChromaDB vector store wrapper."""
    
    def __init__(
        self,
        db_path: str = settings.chromadb_path,
        collection_name: str = "documents",
        persist: bool = settings.chromadb_persist
    ):
        """
        Initialize vector store.
        
        Args:
            db_path: Path to store ChromaDB
            collection_name: Name of the collection
            persist: Whether to persist to disk
        """
        self.db_path = db_path
        self.collection_name = collection_name
        self.logger = embedding_logger
        
        # Create directory if needed
        os.makedirs(db_path, exist_ok=True)
        
        # Initialize ChromaDB client
        try:
            if persist:
                self.client = chromadb.PersistentClient(path=db_path)
            else:
                self.client = chromadb.EphemeralClient()
            
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            
            self.logger.info(f"Initialized ChromaDB at {db_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize ChromaDB: {str(e)}")
            raise
    
    def add_documents(
        self,
        documents: List[str],
        embeddings: List[List[float]],
        metadatas: List[Dict],
        ids: List[str]
    ) -> None:
        """
        Add documents to vector store.
        
        Args:
            documents: List of document texts
            embeddings: List of embeddings
            metadatas: List of metadata dictionaries
            ids: List of document IDs
        """
        try:
            self.collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            self.logger.info(f"Added {len(documents)} documents to vector store")
            
        except Exception as e:
            self.logger.error(f"Error adding documents: {str(e)}")
            raise
    
    def search(
        self,
        query_embedding: List[float],
        n_results: int = 5
    ) -> Dict:
        """
        Search vector store.
        
        Args:
            query_embedding: Query embedding vector
            n_results: Number of results to return
            
        Returns:
            Search results with documents, metadatas, distances
        """
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )
            return results
            
        except Exception as e:
            self.logger.error(f"Error searching vector store: {str(e)}")
            raise
    
    def delete_documents(self, ids: List[str]) -> None:
        """
        Delete documents from vector store.
        
        Args:
            ids: List of document IDs to delete
        """
        try:
            self.collection.delete(ids=ids)
            self.logger.info(f"Deleted {len(ids)} documents from vector store")
            
        except Exception as e:
            self.logger.error(f"Error deleting documents: {str(e)}")
            raise
    
    def update_documents(
        self,
        documents: List[str],
        embeddings: List[List[float]],
        metadatas: List[Dict],
        ids: List[str]
    ) -> None:
        """
        Update documents in vector store.
        
        Args:
            documents: List of document texts
            embeddings: List of embeddings
            metadatas: List of metadata dictionaries
            ids: List of document IDs
        """
        try:
            self.collection.upsert(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            self.logger.info(f"Updated {len(documents)} documents in vector store")
            
        except Exception as e:
            self.logger.error(f"Error updating documents: {str(e)}")
            raise
    
    def get_collection_info(self) -> Dict:
        """Get information about the collection."""
        try:
            count = self.collection.count()
            return {
                "collection_name": self.collection_name,
                "document_count": count,
                "db_path": self.db_path
            }
            
        except Exception as e:
            self.logger.error(f"Error getting collection info: {str(e)}")
            raise
    
    def persist(self) -> None:
        """Persist database to disk."""
        try:
            self.client.persist()
            self.logger.info("Database persisted to disk")
            
        except Exception as e:
            self.logger.warning(f"Persist operation not supported: {str(e)}")
    
    def delete_collection(self, collection_name: str = None) -> None:
        """
        Delete a collection.
        
        Args:
            collection_name: Name of collection to delete
        """
        try:
            name = collection_name or self.collection_name
            self.client.delete_collection(name=name)
            self.logger.info(f"Deleted collection: {name}")
            
        except Exception as e:
            self.logger.error(f"Error deleting collection: {str(e)}")
            raise
