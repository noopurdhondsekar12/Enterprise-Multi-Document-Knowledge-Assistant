"""
Tests for PDF processing module.
"""

import pytest
from pathlib import Path
import tempfile

from rag.pdf_processor import PDFProcessor


@pytest.fixture
def pdf_processor():
    """Create PDF processor instance."""
    return PDFProcessor()


@pytest.fixture
def sample_pdf(tmp_path):
    """Create a sample PDF for testing."""
    # This would require a real PDF file or PyPDF library to create one
    # For now, we'll create a mock PDF path
    pdf_path = tmp_path / "test.pdf"
    pdf_path.write_text("Mock PDF content")
    return str(pdf_path)


class TestPDFProcessor:
    """Test suite for PDFProcessor."""
    
    def test_initialization(self, pdf_processor):
        """Test PDFProcessor initialization."""
        assert pdf_processor is not None
        assert pdf_processor.supported_formats == ['.pdf', '.PDF']
    
    def test_clean_text(self, pdf_processor):
        """Test text cleaning."""
        raw_text = "Line 1\n\n\n\nLine 2   \n  Line 3"
        cleaned = pdf_processor._clean_text(raw_text)
        
        assert "Line 1" in cleaned
        assert "Line 2" in cleaned
        assert "Line 3" in cleaned
        # Should not have excessive newlines
        assert "\n\n\n" not in cleaned
