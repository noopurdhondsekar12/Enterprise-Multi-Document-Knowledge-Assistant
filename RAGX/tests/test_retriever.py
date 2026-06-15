"""
Tests for retriever module.
"""

import pytest
from rag.retriever import BM25Retriever, KeywordRetriever, HybridRetriever


class TestKeywordRetriever:
    """Test suite for keyword retrieval."""
    
    @pytest.fixture
    def sample_documents(self):
        """Sample documents for testing."""
        return [
            "Machine learning is a subset of artificial intelligence",
            "Deep learning uses neural networks with multiple layers",
            "Natural language processing handles text and language tasks",
            "Computer vision focuses on image and video analysis"
        ]
    
    @pytest.fixture
    def keyword_retriever(self, sample_documents):
        """Create keyword retriever with sample documents."""
        retriever = KeywordRetriever(sample_documents)
        return retriever
    
    def test_initialization(self, keyword_retriever):
        """Test KeywordRetriever initialization."""
        assert keyword_retriever is not None
        assert keyword_retriever.bm25_index is not None
    
    def test_retrieve(self, keyword_retriever):
        """Test keyword retrieval."""
        query = "machine learning"
        results = keyword_retriever.retrieve(query, top_k=2)
        
        assert len(results) > 0
        assert results[0]['retrieval_method'] == 'keyword'
        assert results[0]['score'] > 0


class TestHybridRetriever:
    """Test suite for hybrid retrieval."""
    
    def test_hybrid_combination(self):
        """Test that hybrid retriever combines both methods."""
        # This would require mock retrievers
        # Placeholder for integration test
        pass
