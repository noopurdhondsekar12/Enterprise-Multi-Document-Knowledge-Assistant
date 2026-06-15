"""
Text chunking strategies for document processing.
"""

from typing import List, Dict
from abc import ABC, abstractmethod
import re

from langchain.text_splitter import RecursiveCharacterTextSplitter
from utils.logger import pdf_logger


class ChunkingStrategy(ABC):
    """Abstract base class for chunking strategies."""
    
    @abstractmethod
    def chunk(self, text: str, metadata: Dict) -> List[Dict]:
        """
        Chunk text according to strategy.
        
        Args:
            text: Text to chunk
            metadata: Document metadata
            
        Returns:
            List of chunks with metadata
        """
        pass


class RecursiveCharacterChunker(ChunkingStrategy):
    """
    Recursive character-level text splitter.
    Splits text at sentence, paragraph, and line boundaries.
    """
    
    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 200):
        """
        Initialize recursive chunker.
        
        Args:
            chunk_size: Target chunk size in characters
            chunk_overlap: Overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.logger = pdf_logger
        
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    def chunk(self, text: str, metadata: Dict) -> List[Dict]:
        """Chunk text using recursive character splitting."""
        chunks = self.splitter.split_text(text)
        
        result = []
        for idx, chunk_text in enumerate(chunks):
            chunk_data = {
                "content": chunk_text,
                "chunk_id": f"{metadata.get('document_id', 'unknown')}_{idx}",
                "document_id": metadata.get("document_id"),
                "file_name": metadata.get("file_name"),
                "page_number": metadata.get("page_number", 0),
                "chunk_index": idx,
                "total_chunks": len(chunks)
            }
            result.append(chunk_data)
        
        self.logger.info(f"Created {len(result)} chunks from document")
        return result


class SemanticChunker(ChunkingStrategy):
    """
    Semantic-aware chunking that respects sentence boundaries.
    Splits text based on sentence structure and content length.
    """
    
    def __init__(self, target_size: int = 800):
        """
        Initialize semantic chunker.
        
        Args:
            target_size: Target chunk size in characters
        """
        self.target_size = target_size
        self.logger = pdf_logger
    
    def chunk(self, text: str, metadata: Dict) -> List[Dict]:
        """Chunk text using semantic boundaries."""
        # Split by sentences
        sentences = self._split_sentences(text)
        
        chunks = []
        current_chunk = []
        current_size = 0
        
        for sentence in sentences:
            sentence_size = len(sentence)
            
            # If adding sentence exceeds target, start new chunk
            if current_size + sentence_size > self.target_size and current_chunk:
                chunk_text = " ".join(current_chunk)
                chunks.append(chunk_text)
                current_chunk = [sentence]
                current_size = sentence_size
            else:
                current_chunk.append(sentence)
                current_size += sentence_size
        
        # Add remaining chunk
        if current_chunk:
            chunks.append(" ".join(current_chunk))
        
        result = []
        for idx, chunk_text in enumerate(chunks):
            chunk_data = {
                "content": chunk_text,
                "chunk_id": f"{metadata.get('document_id', 'unknown')}_{idx}",
                "document_id": metadata.get("document_id"),
                "file_name": metadata.get("file_name"),
                "page_number": metadata.get("page_number", 0),
                "chunk_index": idx,
                "total_chunks": len(chunks)
            }
            result.append(chunk_data)
        
        self.logger.info(f"Created {len(result)} semantic chunks from document")
        return result
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        # Use regex to split on sentence boundaries
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]


class SlidingWindowChunker(ChunkingStrategy):
    """
    Fixed-size sliding window chunker with overlap.
    Simple and deterministic chunking strategy.
    """
    
    def __init__(self, chunk_size: int = 800, overlap: int = 200):
        """
        Initialize sliding window chunker.
        
        Args:
            chunk_size: Size of each chunk in characters
            overlap: Number of overlapping characters between chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.logger = pdf_logger
    
    def chunk(self, text: str, metadata: Dict) -> List[Dict]:
        """Chunk text using sliding window."""
        chunks = []
        start = 0
        
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            chunk_text = text[start:end]
            chunks.append(chunk_text)
            start = end - self.overlap
        
        result = []
        for idx, chunk_text in enumerate(chunks):
            chunk_data = {
                "content": chunk_text,
                "chunk_id": f"{metadata.get('document_id', 'unknown')}_{idx}",
                "document_id": metadata.get("document_id"),
                "file_name": metadata.get("file_name"),
                "page_number": metadata.get("page_number", 0),
                "chunk_index": idx,
                "total_chunks": len(chunks)
            }
            result.append(chunk_data)
        
        self.logger.info(f"Created {len(result)} sliding window chunks from document")
        return result


class ChunkingPipeline:
    """Orchestrates the chunking process."""
    
    def __init__(self, strategy: str = "recursive", **kwargs):
        """
        Initialize chunking pipeline.
        
        Args:
            strategy: Chunking strategy ("recursive", "semantic", "sliding_window")
            **kwargs: Strategy-specific parameters
        """
        self.logger = pdf_logger
        
        strategies = {
            "recursive": RecursiveCharacterChunker(**kwargs),
            "semantic": SemanticChunker(**kwargs),
            "sliding_window": SlidingWindowChunker(**kwargs)
        }
        
        if strategy not in strategies:
            raise ValueError(f"Unknown strategy: {strategy}")
        
        self.strategy = strategies[strategy]
        self.logger.info(f"Using chunking strategy: {strategy}")
    
    def process_document(self, text: str, metadata: Dict) -> List[Dict]:
        """
        Process document using configured strategy.
        
        Args:
            text: Document text
            metadata: Document metadata
            
        Returns:
            List of chunks
        """
        try:
            chunks = self.strategy.chunk(text, metadata)
            return chunks
        except Exception as e:
            self.logger.error(f"Error chunking document: {str(e)}")
            raise
