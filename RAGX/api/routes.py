"""
API routes for document management and querying.
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
import os
import uuid

from rag.pdf_processor import PDFProcessor
from rag.chunking import ChunkingPipeline
from rag.embeddings import EmbeddingService
from services.vector_db import VectorStore
from services.llm import OllamaLLM
from services.memory import ConversationMemory, FeedbackCollector
from rag.retriever import SemanticRetriever, KeywordRetriever, HybridRetriever
from rag.reranker import Reranker, SimpleReranker
from configs.settings import settings
from utils.logger import app_logger

router = APIRouter(prefix="/api", tags=["RAG"])

# Initialize services (lazy loading)
_services = {}

def get_services():
    """Lazy initialize services."""
    global _services
    
    if not _services:
        app_logger.info("Initializing RAG services...")
        
        _services['pdf_processor'] = PDFProcessor()
        _services['chunking_pipeline'] = ChunkingPipeline(
            strategy="recursive",
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )
        _services['embedding_service'] = EmbeddingService()
        _services['vector_store'] = VectorStore()
        _services['llm'] = OllamaLLM()
        _services['memory'] = ConversationMemory()
        _services['feedback_collector'] = FeedbackCollector()
        
        # Initialize retrievers
        semantic_retriever = SemanticRetriever(
            _services['vector_store'],
            _services['embedding_service']
        )
        keyword_retriever = KeywordRetriever()
        
        _services['hybrid_retriever'] = HybridRetriever(
            semantic_retriever,
            keyword_retriever,
            semantic_weight=settings.semantic_weight,
            keyword_weight=settings.keyword_weight
        )
        
        # Initialize reranker
        try:
            _services['reranker'] = Reranker()
        except Exception as e:
            app_logger.warning(f"Failed to load reranker, using simple reranker: {str(e)}")
            _services['reranker'] = SimpleReranker()
        
        app_logger.info("All services initialized successfully")
    
    return _services


# Request/Response Models
class UploadResponse(BaseModel):
    """Response for document upload."""
    document_id: str
    file_name: str
    pages: int
    chunks: int
    status: str


class QueryRequest(BaseModel):
    """Request for querying documents."""
    session_id: str
    question: str
    top_k: int = 5
    use_reranking: bool = True


class Citation(BaseModel):
    """Citation information."""
    file: str
    page: int


class QueryResponse(BaseModel):
    """Response for query."""
    answer: str
    citations: List[Citation]
    retrieval_method: str
    session_id: str


# Upload endpoint
@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a PDF document.
    
    - **file**: PDF file to upload
    
    Returns:
    - Document ID
    - File name
    - Number of pages
    - Number of chunks
    """
    try:
        services = get_services()
        
        # Save uploaded file
        file_path = os.path.join(settings.uploaded_docs_dir, file.filename)
        with open(file_path, 'wb') as f:
            f.write(await file.read())
        
        app_logger.info(f"Processing uploaded file: {file.filename}")
        
        # Process PDF
        pdf_processor = services['pdf_processor']
        document = pdf_processor.load_pdf(file_path)
        
        # Extract metadata
        metadata = document['metadata']
        
        # Process all pages
        total_chunks = 0
        all_embeddings = []
        all_metadatas = []
        all_documents = []
        all_ids = []
        
        chunking_pipeline = services['chunking_pipeline']
        embedding_service = services['embedding_service']
        
        for page in document['pages']:
            # Update page metadata
            page_metadata = metadata.copy()
            page_metadata['page_number'] = page['page_number']
            
            # Chunk page text
            chunks = chunking_pipeline.process_document(
                page['cleaned_text'],
                page_metadata
            )
            
            # Generate embeddings
            chunk_texts = [chunk['content'] for chunk in chunks]
            embeddings = embedding_service.embed_batch(chunk_texts)
            
            # Prepare data
            for chunk, embedding in zip(chunks, embeddings):
                all_documents.append(chunk['content'])
                all_embeddings.append(embedding.tolist())
                all_metadatas.append(chunk)
                all_ids.append(chunk['chunk_id'])
                total_chunks += 1
        
        # Store in vector database
        vector_store = services['vector_store']
        vector_store.add_documents(
            documents=all_documents,
            embeddings=all_embeddings,
            metadatas=all_metadatas,
            ids=all_ids
        )
        
        app_logger.info(f"Stored {total_chunks} chunks for document {metadata['document_id']}")
        
        return UploadResponse(
            document_id=metadata['document_id'],
            file_name=metadata['file_name'],
            pages=document['total_pages'],
            chunks=total_chunks,
            status="success"
        )
        
    except Exception as e:
        app_logger.error(f"Error uploading document: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


# Query endpoint
@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """
    Query the document database.
    
    - **session_id**: Unique session identifier
    - **question**: User's question
    - **top_k**: Number of documents to retrieve
    - **use_reranking**: Whether to use reranking
    
    Returns:
    - Answer text
    - Citations with file names and page numbers
    """
    try:
        services = get_services()
        
        app_logger.info(f"Processing query: {request.question[:50]}...")
        
        # Retrieve documents
        retriever = services['hybrid_retriever']
        retrieved = retriever.retrieve(request.question, top_k=request.top_k * 2)
        
        # Rerank if enabled
        if request.use_reranking and retrieved:
            reranker = services['reranker']
            retrieved = reranker.rerank(request.question, retrieved, top_k=request.top_k)
        
        # Prepare context
        context_texts = [doc['content'] for doc in retrieved]
        context = "\n\n---\n\n".join(context_texts)
        
        # Get chat history
        memory = services['memory']
        chat_history = memory.get_history(request.session_id, limit=5)
        
        # Generate answer
        llm = services['llm']
        answer = llm.generate(
            prompt=request.question,
            context=context,
            chat_history=chat_history
        )
        
        # Generate citations
        citations = []
        for doc in retrieved:
            citation = Citation(
                file=doc['metadata'].get('file_name', 'unknown'),
                page=doc['metadata'].get('page_number', 0)
            )
            citations.append(citation)
        
        # Store in memory
        memory.add_message(
            request.session_id,
            "user",
            request.question,
            {"retrieval_method": retrieved[0].get('retrieval_method', 'unknown')}
        )
        memory.add_message(
            request.session_id,
            "assistant",
            answer,
            {"citations_count": len(citations)}
        )
        
        app_logger.info(f"Generated answer with {len(citations)} citations")
        
        return QueryResponse(
            answer=answer,
            citations=citations,
            retrieval_method=retrieved[0].get('retrieval_method', 'unknown') if retrieved else 'none',
            session_id=request.session_id
        )
        
    except Exception as e:
        app_logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


# Streaming query endpoint
@router.post("/query-stream")
async def query_stream(request: QueryRequest):
    """Stream query responses similar to ChatGPT."""
    try:
        services = get_services()
        
        # Retrieve documents
        retriever = services['hybrid_retriever']
        retrieved = retriever.retrieve(request.question, top_k=request.top_k * 2)
        
        # Rerank if enabled
        if request.use_reranking and retrieved:
            reranker = services['reranker']
            retrieved = reranker.rerank(request.question, retrieved, top_k=request.top_k)
        
        # Prepare context
        context_texts = [doc['content'] for doc in retrieved]
        context = "\n\n---\n\n".join(context_texts)
        
        # Get chat history
        memory = services['memory']
        chat_history = memory.get_history(request.session_id, limit=5)
        
        # Stream answer
        llm = services['llm']
        
        def generate():
            for token in llm.stream_generate(
                prompt=request.question,
                context=context,
                chat_history=chat_history
            ):
                yield token
        
        return StreamingResponse(generate(), media_type="text/event-stream")
        
    except Exception as e:
        app_logger.error(f"Error in streaming query: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


# Collection info endpoint
@router.get("/collection-info")
async def get_collection_info():
    """Get information about the vector collection."""
    try:
        services = get_services()
        vector_store = services['vector_store']
        info = vector_store.get_collection_info()
        return info
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# Feedback endpoint
@router.post("/feedback")
async def submit_feedback(
    session_id: str,
    message_index: int,
    rating: int,
    feedback_text: Optional[str] = None
):
    """Submit feedback on a response."""
    try:
        services = get_services()
        feedback_collector = services['feedback_collector']
        
        feedback_collector.save_feedback(
            session_id,
            message_index,
            rating,
            feedback_text
        )
        
        return {"status": "feedback received", "session_id": session_id}
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
