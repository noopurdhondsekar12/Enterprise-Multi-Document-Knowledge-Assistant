# RAGX Development Guide

## Development Setup

### 1. Environment Setup

```bash
# Clone repository
git clone https://github.com/yourusername/RAGX.git
cd RAGX

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Optional: Install development dependencies
pip install pytest pytest-cov black flake8 mypy
```

### 2. Configuration

```bash
# Copy example environment
cp .env.example .env

# Update .env with your settings
# Example for development:
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=DEBUG
```

### 3. Initialize System

```bash
# Create directories and sample documents
python setup.py
```

### 4. Start Services

Terminal 1 - Ollama:
```bash
ollama pull llama2
ollama serve
```

Terminal 2 - FastAPI Backend:
```bash
python main.py dev
```

Terminal 3 - Streamlit Frontend:
```bash
streamlit run frontend/app.py
```

---

## Code Structure & Conventions

### Module Organization

```
rag/                   # RAG pipeline components
├── pdf_processor.py   # PDF loading/extraction
├── chunking.py        # Text chunking strategies
├── embeddings.py      # Embedding generation
├── retriever.py       # Search implementations
└── reranker.py        # Result reranking

services/              # Business logic services
├── vector_db.py       # Vector database wrapper
├── llm.py             # LLM interface
└── memory.py          # Conversation memory

api/                   # FastAPI routes
└── routes.py          # API endpoints

configs/               # Configuration
├── settings.py        # Environment settings
└── prompts.py         # Prompt templates
```

### Naming Conventions

- **Classes**: `PascalCase` (e.g., `PDFProcessor`)
- **Functions**: `snake_case` (e.g., `load_pdf()`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `MAX_CHUNK_SIZE`)
- **Private methods**: `_snake_case` (e.g., `_clean_text()`)

### Code Style

Follow PEP 8:
```bash
# Format code
black .

# Check code style
flake8

# Type checking
mypy rag/ services/ api/
```

---

## Feature Development

### Adding a New Chunking Strategy

1. **Create strategy class** in `rag/chunking.py`:

```python
class MyChunker(ChunkingStrategy):
    """Custom chunking strategy."""
    
    def chunk(self, text: str, metadata: Dict) -> List[Dict]:
        """Implement chunking logic."""
        # Your implementation
        pass
```

2. **Register in factory**:

```python
strategies = {
    "my_chunker": MyChunker(**kwargs),
    # ... existing strategies
}
```

3. **Update .env**:

```env
CHUNKING_STRATEGY=my_chunker
```

4. **Test**:

```python
# tests/test_chunking.py
def test_my_chunker():
    chunker = MyChunker()
    chunks = chunker.chunk("test text", {})
    assert len(chunks) > 0
```

### Adding a New Retriever

1. **Implement retriever** in `rag/retriever.py`:

```python
class MyRetriever(BaseRetriever):
    def retrieve(self, query: str, top_k: int) -> List[Dict]:
        # Your retrieval logic
        pass
```

2. **Integrate in routes** (`api/routes.py`):

```python
retriever = MyRetriever()
results = retriever.retrieve(query, top_k)
```

### Adding an API Endpoint

1. **Create route** in `api/routes.py`:

```python
@router.post("/my-endpoint")
async def my_endpoint(request: MyRequest):
    """Endpoint documentation."""
    # Implementation
    return {"result": "..."}
```

2. **Add test** in `tests/test_api.py`:

```python
def test_my_endpoint(client):
    response = client.post("/api/my-endpoint", json={...})
    assert response.status_code == 200
```

---

## Testing

### Run Tests

```bash
# All tests
pytest

# Specific file
pytest tests/test_api.py

# With coverage
pytest --cov=rag --cov=services --cov=api --cov-report=html

# Watch mode
pytest-watch

# Verbose
pytest -v
```

### Writing Tests

```python
import pytest
from fastapi.testclient import TestClient

@pytest.fixture
def client():
    return TestClient(app)

class TestMyFeature:
    def test_something(self, client):
        response = client.post("/api/endpoint", json={...})
        assert response.status_code == 200
```

---

## Debugging

### Enable Debug Logging

```env
LOG_LEVEL=DEBUG
DEBUG=true
```

### VS Code Debugging

`.vscode/launch.json`:
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: FastAPI",
            "type": "python",
            "request": "launch",
            "module": "uvicorn",
            "args": ["main:app", "--reload"],
            "jinja": true,
            "console": "integratedTerminal"
        }
    ]
}
```

### Common Issues

**Model Loading Error:**
```bash
# Verify Ollama
curl http://localhost:11434/api/tags

# Pull model
ollama pull llama2
```

**Memory Issues:**
```env
# Reduce batch size
EMBEDDING_BATCH_SIZE=16

# Use smaller model
OLLAMA_MODEL=neural-chat
```

---

## Performance Profiling

### Profile Code

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# Code to profile
result = expensive_function()

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)
```

### Benchmark Retrieval

```bash
# Use Apache Bench or wrk
ab -n 1000 -c 10 http://localhost:8000/api/collection-info
```

---

## Documentation

### Docstring Format

```python
def my_function(param1: str, param2: int) -> Dict:
    """
    Brief description.
    
    Longer description if needed.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When something is wrong
        
    Example:
        >>> result = my_function("test", 42)
    """
    pass
```

---

## Deployment

### Production Build

```bash
# Build Docker image
docker build -t ragx:latest .

# Run container
docker run -p 8000:8000 -p 8501:8501 ragx:latest
```

### Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

---

## Contributing

1. Create feature branch: `git checkout -b feature/my-feature`
2. Make changes and commit: `git commit -am 'Add feature'`
3. Push to branch: `git push origin feature/my-feature`
4. Create Pull Request

### PR Checklist

- [ ] Code follows PEP 8
- [ ] All tests pass
- [ ] New tests added for new features
- [ ] Documentation updated
- [ ] No debug code committed
- [ ] Commit messages are clear

---

## Release Process

```bash
# Update version in __init__.py
# Update CHANGELOG.md
# Create tag
git tag -a v1.2.0 -m "Release version 1.2.0"
git push origin v1.2.0

# Build and push
docker build -t ragx:1.2.0 .
docker push yourusername/ragx:1.2.0
```

---

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangChain Docs](https://python.langchain.com/)
- [ChromaDB Guide](https://docs.trychroma.com/)
- [Python Best Practices](https://pep8.org/)
- [Testing Guide](https://docs.pytest.org/)

---

Happy coding! 🚀
