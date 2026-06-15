# RAGX - Enterprise Multi-Document Knowledge Assistant

A production-grade **Retrieval-Augmented Generation (RAG)** system for enterprise knowledge management. RAGX allows organizations to upload multiple documents, create a searchable knowledge base, and generate accurate answers with source citations using local LLMs.

![RAGX](https://img.shields.io/badge/RAGX-Enterprise%20RAG-blue) ![Python](https://img.shields.io/badge/Python-3.11+-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.100-green) ![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 🎯 Features

### Core RAG Capabilities
- ✅ **Multi-PDF Upload & Processing** - Batch upload documents with metadata extraction
- ✅ **Advanced Chunking** - Recursive, semantic, and sliding-window chunking strategies
- ✅ **Hybrid Search** - Combine semantic search (vector) + keyword search (BM25)
- ✅ **Reranking** - BAAI/bge-reranker-base for precision retrieval
- ✅ **Source Citations** - Every answer includes document references with page numbers
- ✅ **Streaming Responses** - Real-time token streaming like ChatGPT
- ✅ **Conversational Memory** - Session-based chat history with context

### Advanced Features
- 🔧 **Query Rewriting Agent** - Reformulate queries for better retrieval
- 🔧 **OCR Support** - Handle scanned PDFs (with pytesseract)
- 🔧 **Document Summarization** - Auto-summarize uploaded documents
- 🔧 **JWT Authentication** - Secure API access
- 🔧 **Redis Caching** - Performance optimization
- 🔧 **Feedback Collection** - Track response quality
- 🔧 **Analytics Dashboard** - Monitor system performance
- 🔧 **Evaluation Framework** - RAGAS-based metrics (faithfulness, relevance, precision)

### Production Features
- 📊 **Structured Logging** - Comprehensive logging for debugging
- 📦 **Docker Support** - One-command deployment
- ⚙️ **.env Configuration** - Easy environment setup
- 🧪 **Test Suite** - Unit and integration tests (pytest)
- 📚 **API Documentation** - Auto-generated with Swagger/ReDoc
- 🎨 **Streamlit Frontend** - Professional chat interface
- ☁️ **Local LLM Integration** - Ollama with llama2

---

## 🏗️ Architecture

```
                    ┌─────────────────────────┐
                    │   📄 PDF Documents      │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼─────────────┐
                    │  PDF Processing Pipeline │
                    │  • Text Extraction      │
                    │  • Cleaning             │
                    │  • Metadata             │
                    └────────────┬─────────────┘
                                 │
                ┌────────────────┴────────────────┐
                │    Chunking Strategy            │
                │  • Recursive (800, 200)         │
                │  • Semantic                     │
                │  • Sliding Window               │
                └────────────────┬────────────────┘
                                 │
                ┌────────────────▼────────────────┐
                │  Embedding Service              │
                │  BAAI/bge-small-en-v1.5         │
                │  • Batch Processing             │
                │  • Caching                      │
                └────────────────┬────────────────┘
                                 │
                ┌────────────────▼────────────────┐
                │  ChromaDB Vector Store          │
                │  • Semantic Search              │
                │  • Metadata Management          │
                └─────────────────────────────────┘

                    USER QUERY FLOW:

                    ┌──────────────────┐
                    │ User Question    │
                    └────────┬─────────┘
                             │
            ┌────────────────┴────────────────┐
            │    Hybrid Retrieval             │
            │  • Vector Similarity (60%)      │
            │  • BM25 Keywords (40%)          │
            └────────────────┬────────────────┘
                             │
                ┌────────────▼────────────┐
                │   Top 20 Documents      │
                └────────────┬────────────┘
                             │
                ┌────────────▼────────────┐
                │   Reranker              │
                │ BAAI/bge-reranker-base  │
                └────────────┬────────────┘
                             │
                ┌────────────▼────────────┐
                │   Top 5 Documents       │
                └────────────┬────────────┘
                             │
            ┌────────────────▼────────────────┐
            │  LLM Inference (Ollama/Llama2)  │
            │  • Generate Answer              │
            │  • Extract Citations            │
            │  • Streaming Response           │
            └────────────────┬────────────────┘
                             │
                ┌────────────▼────────────┐
                │   Response + Citations  │
                │   Session Memory        │
                └────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Ollama with llama2 model
- Docker & Docker Compose (optional)

### Installation

1. **Clone Repository**
```bash
git clone https://github.com/yourusername/RAGX.git
cd RAGX
```

2. **Create Virtual Environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure Environment**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Download Model (Ollama)**
```bash
ollama pull llama2
ollama serve  # In another terminal
```

6. **Run FastAPI Backend**
```bash
python main.py dev  # Development mode
python main.py prod # Production mode
```

7. **Run Streamlit Frontend** (in another terminal)
```bash
streamlit run frontend/app.py
```

### Docker Deployment
```bash
docker-compose up -d
```

Access:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Frontend: http://localhost:8501

---

## 📚 API Documentation

### Base URL
```
http://localhost:8000/api
```

### Endpoints

#### 1. Upload Document
```
POST /upload

Body: multipart/form-data
  - file: PDF file

Response:
{
  "document_id": "uuid",
  "file_name": "document.pdf",
  "pages": 10,
  "chunks": 45,
  "status": "success"
}
```

#### 2. Query Documents
```
POST /query

Body: JSON
{
  "session_id": "unique-session-id",
  "question": "What are security requirements?",
  "top_k": 5,
  "use_reranking": true
}

Response:
{
  "answer": "The security requirements include...",
  "citations": [
    {"file": "policy.pdf", "page": 5},
    {"file": "manual.pdf", "page": 12}
  ],
  "retrieval_method": "hybrid",
  "session_id": "unique-session-id"
}
```

#### 3. Stream Query
```
POST /query-stream

Same as /query but returns Server-Sent Events (SSE)
```

#### 4. Collection Info
```
GET /collection-info

Response:
{
  "collection_name": "documents",
  "document_count": 125,
  "db_path": "./chroma_db"
}
```

#### 5. Submit Feedback
```
POST /feedback

Parameters:
  - session_id: string
  - message_index: int
  - rating: int (1-5)
  - feedback_text: string (optional)

Response:
{
  "status": "feedback received",
  "session_id": "..."
}
```

### cURL Examples

**Upload PDF:**
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@document.pdf"
```

**Query:**
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "session-123",
    "question": "What is the main topic?",
    "top_k": 5
  }'
```

---

## ⚙️ Configuration

Edit `.env` file:

```env
# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# Embeddings
EMBEDDING_MODEL=BAAI/bge-small-en-v1.5
EMBEDDING_BATCH_SIZE=32

# Reranker
RERANKER_MODEL=BAAI/bge-reranker-base

# Chunking
CHUNK_SIZE=800
CHUNK_OVERLAP=200

# Retrieval
TOP_K_RETRIEVAL=20
TOP_K_RERANKED=5
SEMANTIC_WEIGHT=0.6
KEYWORD_WEIGHT=0.4

# Storage
CHROMADB_PATH=./chroma_db
CHROMADB_PERSIST=true

# API
API_PORT=8000
API_HOST=0.0.0.0

# Logging
LOG_LEVEL=INFO
LOG_DIR=./logs

# Redis (optional)
REDIS_URL=redis://localhost:6379

# Environment
ENVIRONMENT=development
DEBUG=true
```

---

## 📁 Project Structure

```
RAGX/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app setup
├── api/
│   ├── __init__.py
│   ├── routes.py               # API endpoints
├── rag/
│   ├── __init__.py
│   ├── pdf_processor.py        # PDF loading & extraction
│   ├── chunking.py             # Text chunking strategies
│   ├── embeddings.py           # Embedding generation
│   ├── retriever.py            # Search strategies
│   ├── reranker.py             # Result reranking
├── services/
│   ├── __init__.py
│   ├── vector_db.py            # ChromaDB wrapper
│   ├── llm.py                  # Ollama interface
│   ├── memory.py               # Conversation memory
├── configs/
│   ├── __init__.py
│   ├── settings.py             # Environment settings
│   ├── prompts.py              # Prompt templates
├── utils/
│   ├── __init__.py
│   ├── logger.py               # Logging setup
├── evaluation/
│   ├── __init__.py
│   ├── ragas_eval.py           # RAGAS metrics
├── tests/
│   ├── __init__.py
│   ├── test_pdf_processor.py
│   ├── test_retriever.py
│   ├── test_api.py
├── frontend/
│   ├── __init__.py
│   ├── app.py                  # Streamlit UI
├── uploaded_docs/              # Uploaded PDFs
├── chat_history/               # Session history
├── chroma_db/                  # Vector database
├── logs/                       # Application logs
├── main.py                     # Entry point
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
├── Dockerfile                  # Docker configuration
├── docker-compose.yml          # Docker Compose setup
└── README.md                   # This file
```

---

## 🧪 Testing

Run tests with pytest:

```bash
# All tests
pytest

# Specific test file
pytest tests/test_api.py

# With coverage
pytest --cov=rag --cov=services --cov=api
```

---

## 📊 Logging

Logs are stored in `./logs/`:
- `ragx_app.log` - Application logs
- `ragx_pdf.log` - PDF processing
- `ragx_embeddings.log` - Embedding operations
- `ragx_retrieval.log` - Retrieval operations
- `ragx_llm.log` - LLM interactions

Configure log level in `.env`:
```
LOG_LEVEL=DEBUG|INFO|WARNING|ERROR|CRITICAL
```

---

## 🚀 Deployment

### Docker
```bash
docker-compose up -d
```

### Kubernetes (Optional)
```bash
kubectl apply -f k8s/
```

### Manual Server
```bash
# Install dependencies
pip install -r requirements.txt

# Start backend
python main.py prod &

# Start frontend
streamlit run frontend/app.py &

# Monitor logs
tail -f logs/ragx_app.log
```

---

## 🔄 Advanced Usage

### Custom Chunking Strategy
```python
from rag.chunking import ChunkingPipeline

# Use semantic chunking
pipeline = ChunkingPipeline(strategy="semantic", target_size=1000)
chunks = pipeline.process_document(text, metadata)
```

### Hybrid Search Configuration
```python
from rag.retriever import HybridRetriever

retriever = HybridRetriever(
    semantic_retriever,
    keyword_retriever,
    semantic_weight=0.7,  # Increase semantic importance
    keyword_weight=0.3
)
```

### Custom Prompt Template
Edit `configs/prompts.py` to customize RAG behavior.

---

## 📈 Performance Tuning

### Embedding Generation
- Adjust `EMBEDDING_BATCH_SIZE` for VRAM constraints
- Enable `EMBEDDING_CACHE_ENABLED` for repeated queries

### Retrieval
- Increase `TOP_K_RETRIEVAL` for broader context
- Adjust `SEMANTIC_WEIGHT` vs `KEYWORD_WEIGHT`
- Disable reranking for speed trade-off

### LLM
- Use smaller models (neural-chat) for faster inference
- Adjust temperature for consistency vs creativity
- Implement prompt caching for common questions

---

## 🐛 Troubleshooting

### Ollama Connection Error
```bash
# Verify Ollama is running
curl http://localhost:11434/api/tags

# Pull model if missing
ollama pull llama2
```

### Out of Memory
```env
# Reduce batch size
EMBEDDING_BATCH_SIZE=16

# Use smaller model
OLLAMA_MODEL=neural-chat
```

### Slow Retrieval
```env
# Disable reranking
USE_RERANKING=false

# Reduce TOP_K
TOP_K_RETRIEVAL=10
```

---

## 📚 Resources

- [LangChain Documentation](https://python.langchain.com/)
- [ChromaDB Docs](https://docs.trychroma.com/)
- [Ollama Models](https://ollama.ai/library)
- [BAAI Embeddings](https://huggingface.co/BAAI/bge-small-en-v1.5)
- [RAGAS Metrics](https://github.com/explodinggradients/ragas)

---

## 🎓 Resume Worthy Features

This project demonstrates:

✅ **AI/ML Engineering**
- Prompt engineering
- Embedding generation & retrieval
- LLM integration & streaming
- Reranking & ranking algorithms

✅ **Software Engineering**
- FastAPI production setup
- Async/await patterns
- Microservices architecture
- Docker containerization

✅ **Data Engineering**
- Vector database management
- Text processing & NLP
- Batch processing
- Caching strategies

✅ **DevOps**
- Docker & Docker Compose
- Configuration management
- Logging & monitoring
- Error handling

---

## 🤝 Contributing

Contributions welcome! Areas for enhancement:
- More chunking strategies
- Additional rerankers
- LangSmith integration
- GraphQL API
- Kubernetes deployment

---

## 📄 License

MIT License - see LICENSE file

---

## 🙌 Acknowledgments

Built with:
- [LangChain](https://langchain.com/)
- [ChromaDB](https://www.trychroma.com/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Streamlit](https://streamlit.io/)
- [Ollama](https://ollama.ai/)

---

## 📞 Support

- Issues: GitHub Issues
- Discussions: GitHub Discussions
- Email: support@ragx.example.com

---

**RAGX** - Enterprise Knowledge Assistant
*Making RAG production-ready* 🚀
