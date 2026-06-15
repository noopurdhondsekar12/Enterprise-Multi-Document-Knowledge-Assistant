"""
Retrieval strategies: semantic search, keyword search, hybrid search.
"""

from typing import List, Dict, Tuple
from abc import ABC, abstractmethod
import math

from rank_bm25 import BM25Okapi

from configs.settings import settings
from utils.logger import retrieval_logger


class BaseRetriever(ABC):
    """Abstract base class for retrievers."""
    
    @abstractmethod
    def retrieve(self, query: str, top_k: int) -> List[Dict]:
        """Retrieve relevant documents."""
        pass


class SemanticRetriever(BaseRetriever):
    """Vector similarity-based retrieval."""
    
    def __init__(self, vector_store, embedding_service):
        """
        Initialize semantic retriever.
        
        Args:
            vector_store: ChromaDB vector store
            embedding_service: Embedding service for query encoding
        """
        self.vector_store = vector_store
        self.embedding_service = embedding_service
        self.logger = retrieval_logger
    
    def retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Retrieve documents using semantic similarity.
        
        Args:
            query: Query text
            top_k: Number of results to return
            
        Returns:
            List of retrieved documents with metadata
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_service.embed(query)
            
            # Search vector store
            results = self.vector_store.search(
                query_embedding=query_embedding.tolist(),
                n_results=top_k
            )
            
            # Format results
            retrieved_docs = []
            if results['documents'] and len(results['documents']) > 0:
                for doc, metadata, distance in zip(
                    results['documents'][0],
                    results['metadatas'][0],
                    results['distances'][0]
                ):
                    # Convert distance to similarity score (cosine distance)
                    similarity = 1 - distance
                    
                    retrieved_docs.append({
                        "content": doc,
                        "metadata": metadata,
                        "score": float(similarity),
                        "retrieval_method": "semantic"
                    })
            
            self.logger.info(f"Semantic retrieval: found {len(retrieved_docs)} documents")
            return retrieved_docs
            
        except Exception as e:
            self.logger.error(f"Error in semantic retrieval: {str(e)}")
            return []


class KeywordRetriever(BaseRetriever):
    """BM25-based keyword retrieval."""
    
    def __init__(self, documents: List[str] = None):
        """
        Initialize keyword retriever.
        
        Args:
            documents: List of documents for building BM25 index
        """
        self.logger = retrieval_logger
        self.documents = documents or []
        self.bm25_index = None
        
        if self.documents:
            self._build_index()
    
    def _build_index(self) -> None:
        """Build BM25 index from documents."""
        try:
            # Tokenize documents
            tokenized_docs = [doc.split() for doc in self.documents]
            self.bm25_index = BM25Okapi(tokenized_docs)
            self.logger.info(f"Built BM25 index with {len(self.documents)} documents")
            
        except Exception as e:
            self.logger.error(f"Error building BM25 index: {str(e)}")
    
    def add_documents(self, documents: List[str]) -> None:
        """Add documents to the index."""
        self.documents.extend(documents)
        self._build_index()
    
    def retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Retrieve documents using BM25 keyword search.
        
        Args:
            query: Query text
            top_k: Number of results to return
            
        Returns:
            List of retrieved documents with metadata
        """
        if not self.bm25_index:
            self.logger.warning("BM25 index not initialized")
            return []
        
        try:
            # Tokenize query
            query_tokens = query.split()
            
            # Get BM25 scores
            scores = self.bm25_index.get_scores(query_tokens)
            
            # Get top-k results
            top_indices = sorted(
                range(len(scores)),
                key=lambda i: scores[i],
                reverse=True
            )[:top_k]
            
            retrieved_docs = []
            for idx in top_indices:
                if scores[idx] > 0:
                    retrieved_docs.append({
                        "content": self.documents[idx],
                        "metadata": {"index": idx},
                        "score": float(scores[idx]),
                        "retrieval_method": "keyword"
                    })
            
            self.logger.info(f"Keyword retrieval: found {len(retrieved_docs)} documents")
            return retrieved_docs
            
        except Exception as e:
            self.logger.error(f"Error in keyword retrieval: {str(e)}")
            return []


class HybridRetriever(BaseRetriever):
    """Hybrid retrieval combining semantic and keyword search."""
    
    def __init__(
        self,
        semantic_retriever: SemanticRetriever,
        keyword_retriever: KeywordRetriever,
        semantic_weight: float = 0.6,
        keyword_weight: float = 0.4
    ):
        """
        Initialize hybrid retriever.
        
        Args:
            semantic_retriever: Semantic search instance
            keyword_retriever: Keyword search instance
            semantic_weight: Weight for semantic results
            keyword_weight: Weight for keyword results
        """
        self.semantic_retriever = semantic_retriever
        self.keyword_retriever = keyword_retriever
        self.semantic_weight = semantic_weight
        self.keyword_weight = keyword_weight
        self.logger = retrieval_logger
    
    def retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Retrieve documents using hybrid approach.
        
        Args:
            query: Query text
            top_k: Number of results to return
            
        Returns:
            List of retrieved documents, reranked by combined score
        """
        try:
            # Get results from both retrievers
            semantic_results = self.semantic_retriever.retrieve(query, top_k * 2)
            keyword_results = self.keyword_retriever.retrieve(query, top_k * 2)
            
            # Combine and deduplicate results
            combined = {}
            
            for doc in semantic_results:
                key = doc['content'][:100]  # Use first 100 chars as key
                if key not in combined:
                    combined[key] = {
                        "content": doc['content'],
                        "metadata": doc['metadata'],
                        "combined_score": 0,
                        "sources": []
                    }
                combined[key]['combined_score'] += doc['score'] * self.semantic_weight
                combined[key]['sources'].append('semantic')
            
            for doc in keyword_results:
                key = doc['content'][:100]
                if key not in combined:
                    combined[key] = {
                        "content": doc['content'],
                        "metadata": doc['metadata'],
                        "combined_score": 0,
                        "sources": []
                    }
                combined[key]['combined_score'] += doc['score'] * self.keyword_weight
                combined[key]['sources'].append('keyword')
            
            # Sort by combined score
            results = sorted(
                combined.values(),
                key=lambda x: x['combined_score'],
                reverse=True
            )[:top_k]
            
            # Format final results
            final_results = []
            for doc in results:
                final_results.append({
                    "content": doc['content'],
                    "metadata": doc['metadata'],
                    "score": doc['combined_score'],
                    "retrieval_method": "hybrid",
                    "sources": doc['sources']
                })
            
            self.logger.info(f"Hybrid retrieval: found {len(final_results)} documents")
            return final_results
            
        except Exception as e:
            self.logger.error(f"Error in hybrid retrieval: {str(e)}")
            return []
