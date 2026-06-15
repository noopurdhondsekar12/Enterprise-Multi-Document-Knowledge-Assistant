"""
Tests for FastAPI endpoints.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


class TestHealthCheck:
    """Test health check endpoint."""
    
    def test_health_endpoint(self, client):
        """Test /health endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        assert "welcome" in response.json()["message"].lower()


class TestDocumentation:
    """Test API documentation."""
    
    def test_swagger_docs(self, client):
        """Test Swagger documentation."""
        response = client.get("/docs")
        assert response.status_code == 200
        assert "swagger" in response.text.lower() or "openapi" in response.text.lower()
    
    def test_redoc_docs(self, client):
        """Test ReDoc documentation."""
        response = client.get("/redoc")
        assert response.status_code == 200


class TestQueryEndpoints:
    """Test query-related endpoints."""
    
    def test_collection_info(self, client):
        """Test collection info endpoint."""
        # This would need services to be initialized
        # Placeholder for integration test
        pass
