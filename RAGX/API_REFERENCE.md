# RAGX API Quick Reference

## Base URL
```
http://localhost:8000
```

---

## 🔥 Quick Examples

### 1. Upload a Document
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@document.pdf"
```

**Response:**
```json
{
  "document_id": "123e4567-e89b-12d3-a456-426614174000",
  "file_name": "document.pdf",
  "pages": 10,
  "chunks": 45,
  "status": "success"
}
```

---

### 2. Query the System
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-123",
    "question": "What are the security requirements?",
    "top_k": 5,
    "use_reranking": true
  }'
```

**Response:**
```json
{
  "answer": "The security requirements include multi-factor authentication...",
  "citations": [
    {"file": "policy.pdf", "page": 5},
    {"file": "manual.pdf", "page": 12}
  ],
  "retrieval_method": "hybrid",
  "session_id": "user-123"
}
```

---

### 3. Stream Response
```bash
curl -N -X POST http://localhost:8000/api/query-stream \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-123",
    "question": "What is this about?",
    "top_k": 5
  }'
```

**Returns:** Server-Sent Events (SSE) with streamed tokens

---

## 📚 API Endpoints

### Upload Document
```
POST /api/upload
Content-Type: multipart/form-data

Parameters:
  file: Binary PDF file

Response: 200 OK
{
  "document_id": "string",
  "file_name": "string",
  "pages": integer,
  "chunks": integer,
  "status": "success"
}

Errors:
  400: Invalid file format
  500: Processing error
```

---

### Query Documents
```
POST /api/query
Content-Type: application/json

Request Body:
{
  "session_id": "string",        # Required: Unique session ID
  "question": "string",          # Required: User's question
  "top_k": integer,              # Optional: Default 5
  "use_reranking": boolean       # Optional: Default true
}

Response: 200 OK
{
  "answer": "string",
  "citations": [
    {
      "file": "string",
      "page": integer
    }
  ],
  "retrieval_method": "string",  # "semantic", "keyword", "hybrid"
  "session_id": "string"
}

Errors:
  400: Invalid query
  500: Processing error
```

---

### Stream Query
```
POST /api/query-stream
Content-Type: application/json

Request Body: Same as /api/query

Response: 200 OK (Stream)
- Returns text/event-stream
- Tokens streamed as they're generated
- No JSON wrapping

Errors:
  400: Invalid query
  500: Processing error
```

---

### Collection Info
```
GET /api/collection-info

Response: 200 OK
{
  "collection_name": "string",
  "document_count": integer,
  "db_path": "string"
}

Errors:
  500: Database error
```

---

### Submit Feedback
```
POST /api/feedback

Query Parameters:
  session_id: string             # Required
  message_index: integer         # Required
  rating: integer (1-5)          # Required
  feedback_text: string          # Optional

Response: 200 OK
{
  "status": "feedback received",
  "session_id": "string"
}

Errors:
  400: Invalid parameters
  500: Storage error
```

---

### Health Check
```
GET /health

Response: 200 OK
{
  "status": "healthy",
  "service": "RAGX"
}
```

---

### Root Endpoint
```
GET /

Response: 200 OK
{
  "message": "Welcome to RAGX - Enterprise RAG System",
  "docs": "/docs",
  "version": "1.0.0"
}
```

---

## 🧪 Testing with Python

### Installation
```bash
pip install requests
```

### Client Code
```python
import requests

# Upload
files = {'file': open('document.pdf', 'rb')}
response = requests.post('http://localhost:8000/api/upload', files=files)
print(response.json())

# Query
response = requests.post('http://localhost:8000/api/query', json={
    'session_id': 'user-123',
    'question': 'What is security?'
})
print(response.json())

# Health
response = requests.get('http://localhost:8000/health')
print(response.json())
```

---

## 🧪 Testing with JavaScript

```javascript
// Upload
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:8000/api/upload', {
  method: 'POST',
  body: formData
})
.then(r => r.json())
.then(data => console.log(data));

// Query
fetch('http://localhost:8000/api/query', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    session_id: 'user-123',
    question: 'What is security?',
    top_k: 5
  })
})
.then(r => r.json())
.then(data => console.log(data));

// Stream Query
fetch('http://localhost:8000/api/query-stream', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    session_id: 'user-123',
    question: 'What is security?'
  })
})
.then(r => r.body.getReader())
.then(reader => {
  // Read streaming response
});
```

---

## 📊 Response Models

### UploadResponse
```python
class UploadResponse(BaseModel):
    document_id: str
    file_name: str
    pages: int
    chunks: int
    status: str
```

### QueryRequest
```python
class QueryRequest(BaseModel):
    session_id: str
    question: str
    top_k: int = 5
    use_reranking: bool = True
```

### Citation
```python
class Citation(BaseModel):
    file: str
    page: int
```

### QueryResponse
```python
class QueryResponse(BaseModel):
    answer: str
    citations: List[Citation]
    retrieval_method: str
    session_id: str
```

---

## ⚡ Performance Tips

1. **Batch Uploads**: Upload multiple PDFs with parallel requests
2. **Caching**: Embedding cache is automatic
3. **Reranking**: Use for precision, disable for speed
4. **Session Management**: Reuse session IDs for context
5. **Query Size**: Ask specific, focused questions

---

## 🔐 Error Handling

### Common Errors

| Code | Error | Reason | Solution |
|------|-------|--------|----------|
| 400 | Invalid file | Wrong format | Use PDF files only |
| 400 | Invalid query | Missing fields | Check request body |
| 500 | Processing error | LLM/DB issue | Check Ollama/ChromaDB |
| 503 | Service unavailable | Ollama down | Start Ollama service |

---

## 🔗 Related Resources

- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Frontend**: http://localhost:8501
- **GitHub**: https://github.com/yourusername/RAGX

---

## 📖 Environment Variables

```env
# API
API_PORT=8000
API_HOST=0.0.0.0

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# Retrieval
TOP_K_RETRIEVAL=20
TOP_K_RERANKED=5
SEMANTIC_WEIGHT=0.6
KEYWORD_WEIGHT=0.4
```

---

## 🚀 Usage Examples

### Python (with Python client)
```python
from example_client import RAGXClient

client = RAGXClient()
result = client.query("What is security?")
print(result['answer'])
for citation in result['citations']:
    print(f"Source: {citation['file']} page {citation['page']}")
```

### cURL (advanced)
```bash
# Upload with progress
curl -X POST http://localhost:8000/api/upload \
  -F "file=@large.pdf" \
  --progress-bar

# Query with timeout
curl -X POST http://localhost:8000/api/query \
  --max-time 30 \
  -H "Content-Type: application/json" \
  -d '{...}'

# Stream with formatting
curl -N http://localhost:8000/api/query-stream \
  -H "Content-Type: application/json" \
  -d '{...}' | jq .
```

---

**Last Updated**: 2026-06-09
**API Version**: 1.0.0
**Status**: Production Ready ✅
