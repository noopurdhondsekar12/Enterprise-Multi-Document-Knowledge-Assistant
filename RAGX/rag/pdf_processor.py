"""
PDF processing and document loading utilities.
"""

import os
from typing import List, Dict, Tuple
from pathlib import Path
from datetime import datetime
import uuid

import fitz  # PyMuPDF

from utils.logger import pdf_logger


class PDFProcessor:
    """Handles PDF loading, text extraction, and metadata extraction."""
    
    def __init__(self):
        """Initialize PDF processor."""
        self.logger = pdf_logger
        self.supported_formats = ['.pdf', '.PDF']
    
    def load_pdf(self, file_path: str) -> Dict:
        """
        Load and extract text from PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Dictionary with document info and pages
            
        Raises:
            ValueError: If file is not a valid PDF
        """
        if not file_path.endswith(tuple(self.supported_formats)):
            raise ValueError(f"File must be a PDF. Got: {file_path}")
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        try:
            document = fitz.open(file_path)
            self.logger.info(f"Successfully opened PDF: {file_path}")
            
            # Extract metadata
            metadata = self._extract_metadata(document, file_path)
            
            # Extract text from all pages
            pages = self._extract_pages(document)
            
            document.close()
            
            return {
                "metadata": metadata,
                "pages": pages,
                "total_pages": len(pages)
            }
            
        except Exception as e:
            self.logger.error(f"Error processing PDF {file_path}: {str(e)}")
            raise
    
    def _extract_metadata(self, document: fitz.Document, file_path: str) -> Dict:
        """Extract metadata from PDF."""
        return {
            "file_name": os.path.basename(file_path),
            "file_size": os.path.getsize(file_path),
            "upload_timestamp": datetime.utcnow().isoformat(),
            "document_id": str(uuid.uuid4()),
            "total_pages": document.page_count,
            "author": document.metadata.get("author", "Unknown"),
            "title": document.metadata.get("title", "Unknown"),
            "creation_date": document.metadata.get("creationDate", "Unknown")
        }
    
    def _extract_pages(self, document: fitz.Document) -> List[Dict]:
        """Extract text from each page."""
        pages = []
        
        for page_num in range(document.page_count):
            page = document[page_num]
            
            # Extract text
            text = page.get_text()
            
            # Clean text
            cleaned_text = self._clean_text(text)
            
            pages.append({
                "page_number": page_num + 1,
                "raw_text": text,
                "cleaned_text": cleaned_text,
                "page_height": page.rect.height,
                "page_width": page.rect.width
            })
        
        return pages
    
    def _clean_text(self, text: str) -> str:
        """
        Clean extracted text.
        
        Args:
            text: Raw text from PDF
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        cleaned = '\n'.join(lines)
        
        # Remove multiple consecutive newlines
        while '\n\n\n' in cleaned:
            cleaned = cleaned.replace('\n\n\n', '\n\n')
        
        return cleaned
    
    def batch_load_pdfs(self, directory: str) -> List[Dict]:
        """
        Load all PDFs from a directory.
        
        Args:
            directory: Path to directory containing PDFs
            
        Returns:
            List of processed documents
        """
        documents = []
        pdf_files = Path(directory).glob('*.pdf')
        
        for pdf_path in pdf_files:
            try:
                doc = self.load_pdf(str(pdf_path))
                documents.append(doc)
                self.logger.info(f"Processed: {pdf_path.name}")
            except Exception as e:
                self.logger.warning(f"Skipped {pdf_path.name}: {str(e)}")
        
        return documents
    
    def extract_ocr_text(self, file_path: str) -> Dict:
        """
        Extract OCR text from scanned PDFs (enhanced feature).
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Dictionary with OCR results
        """
        # Placeholder for OCR implementation with pytesseract
        self.logger.info(f"OCR requested for: {file_path}")
        try:
            import pytesseract
            from PIL import Image
            
            document = fitz.open(file_path)
            ocr_results = []
            
            for page_num in range(document.page_count):
                page = document[page_num]
                # Convert page to image
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                img_data = pix.tobytes("ppm")
                # OCR would happen here
                ocr_results.append({
                    "page": page_num + 1,
                    "status": "OCR placeholder - install pytesseract for full support"
                })
            
            return {"ocr_results": ocr_results}
            
        except ImportError:
            self.logger.warning("pytesseract not installed. Install with: pip install pytesseract")
            return {"error": "OCR not available. Install pytesseract: pip install pytesseract"}
