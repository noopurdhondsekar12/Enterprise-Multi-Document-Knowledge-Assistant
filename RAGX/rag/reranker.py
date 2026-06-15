"""
Reranking module for improving retrieval quality.
"""

from typing import List, Dict, Tuple
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch

from configs.settings import settings
from utils.logger import retrieval_logger


class Reranker:
    """Reranker for improving document relevance scores."""
    
    def __init__(self, model_name: str = settings.reranker_model):
        """
        Initialize reranker.
        
        Args:
            model_name: Name of the reranker model
        """
        self.model_name = model_name
        self.logger = retrieval_logger
        
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
            
            # Use GPU if available
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            self.model = self.model.to(self.device)
            self.model.eval()
            
            self.logger.info(f"Loaded reranker model: {model_name}")
            self.logger.info(f"Using device: {self.device}")
            
        except Exception as e:
            self.logger.error(f"Failed to load reranker model: {str(e)}")
            raise
    
    def rerank(
        self,
        query: str,
        documents: List[Dict],
        top_k: int = settings.top_k_reranked
    ) -> List[Dict]:
        """
        Rerank documents based on query relevance.
        
        Args:
            query: Query text
            documents: List of documents with content and metadata
            top_k: Number of top results to return
            
        Returns:
            Reranked list of documents
        """
        try:
            if not documents:
                return []
            
            # Prepare query-document pairs
            pairs = []
            for doc in documents:
                pairs.append([query, doc['content']])
            
            # Score with reranker
            scores = self._score_pairs(pairs)
            
            # Add scores to documents
            for idx, doc in enumerate(documents):
                doc['reranker_score'] = float(scores[idx])
            
            # Sort by reranker score
            reranked = sorted(
                documents,
                key=lambda x: x['reranker_score'],
                reverse=True
            )[:top_k]
            
            self.logger.info(f"Reranked {len(documents)} documents, returning top {len(reranked)}")
            return reranked
            
        except Exception as e:
            self.logger.error(f"Error in reranking: {str(e)}")
            return documents[:top_k]
    
    def _score_pairs(self, pairs: List[List[str]]) -> torch.Tensor:
        """
        Score query-document pairs.
        
        Args:
            pairs: List of [query, document] pairs
            
        Returns:
            Scores for each pair
        """
        with torch.no_grad():
            # Tokenize pairs
            inputs = self.tokenizer(
                pairs,
                padding=True,
                truncation=True,
                max_length=512,
                return_tensors='pt'
            )
            
            # Move to device
            inputs = {key: val.to(self.device) for key, val in inputs.items()}
            
            # Get scores
            outputs = self.model(**inputs)
            scores = outputs.logits[:, 1]  # Get positive class score
            
            # Apply softmax for normalized scores
            scores = torch.nn.functional.softmax(outputs.logits, dim=1)[:, 1]
            
        return scores.cpu().numpy()


class SimpleReranker:
    """Lightweight reranker using TF-IDF-like scoring (fallback)."""
    
    def __init__(self):
        """Initialize simple reranker."""
        self.logger = retrieval_logger
    
    def rerank(
        self,
        query: str,
        documents: List[Dict],
        top_k: int = 5
    ) -> List[Dict]:
        """
        Rerank documents using simple scoring.
        
        Args:
            query: Query text
            documents: List of documents
            top_k: Number of top results to return
            
        Returns:
            Reranked documents
        """
        try:
            # Tokenize query
            query_terms = set(query.lower().split())
            
            # Score documents based on term overlap
            for doc in documents:
                doc_terms = set(doc['content'].lower().split())
                overlap = len(query_terms & doc_terms)
                total_terms = len(query_terms | doc_terms)
                
                # Jaccard similarity
                similarity = overlap / total_terms if total_terms > 0 else 0
                doc['reranker_score'] = similarity
            
            # Sort by score
            reranked = sorted(
                documents,
                key=lambda x: x['reranker_score'],
                reverse=True
            )[:top_k]
            
            self.logger.info(f"Simple reranked {len(documents)} documents")
            return reranked
            
        except Exception as e:
            self.logger.error(f"Error in simple reranking: {str(e)}")
            return documents[:top_k]
