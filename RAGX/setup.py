"""
Setup script to generate sample documents and initialize the system.
"""

import os
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
import json


def create_sample_pdf(filename: str, title: str, content: str, output_dir: str = "./uploaded_docs"):
    """
    Create a sample PDF document using reportlab.
    
    Args:
        filename: Name of the PDF file
        title: Title of the document
        content: Content text
        output_dir: Directory to save PDF
    """
    # Create output directory if it doesn't exist
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    filepath = os.path.join(output_dir, filename)
    
    # Create PDF
    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter
    
    # Add title
    c.setFont("Helvetica-Bold", 24)
    c.drawString(50, height - 50, title)
    
    # Add content
    c.setFont("Helvetica", 12)
    y_position = height - 100
    
    for line in content.split('\n'):
        if y_position < 50:  # Add new page if needed
            c.showPage()
            y_position = height - 50
        
        if line.strip():
            c.drawString(50, y_position, line[:80])
            y_position -= 20
    
    c.save()
    print(f"✓ Created: {filepath}")


def setup_sample_documents():
    """Create sample documents for testing."""
    
    print("🚀 Setting up sample documents...\n")
    
    # Security Policy Document
    security_content = """INFORMATION SECURITY POLICY

1. OVERVIEW
This document outlines the security requirements and guidelines for all organization members.

2. PASSWORD REQUIREMENTS
- Minimum length: 12 characters
- Must include uppercase and lowercase letters
- Must include numbers and special characters
- Password change required every 90 days

3. DATA CLASSIFICATION
- Public: Can be shared externally
- Internal: For internal use only
- Confidential: Restricted access
- Secret: Highest security level

4. INCIDENT RESPONSE
Report security incidents immediately to the security team.
Response time: Critical (1 hour), High (4 hours), Medium (24 hours)

5. ACCESS CONTROL
- Multi-factor authentication required for sensitive systems
- Role-based access control (RBAC) enforced
- Regular access reviews conducted quarterly"""
    
    # Technical Manual
    manual_content = """TECHNICAL MANUAL - SYSTEM ADMINISTRATION

CHAPTER 1: INSTALLATION
System Requirements:
- CPU: 4 cores minimum
- RAM: 8GB minimum
- Storage: 100GB SSD
- OS: Linux, Windows, macOS

Installation Steps:
1. Download the latest release
2. Extract to preferred location
3. Run installation script
4. Configure settings
5. Start service

CHAPTER 2: CONFIGURATION
The configuration file is located at /etc/config.json

Parameters:
- port: 8080 (default)
- timeout: 30 seconds
- max_connections: 100
- log_level: INFO

CHAPTER 3: TROUBLESHOOTING
Common Issues:
- Connection refused: Check firewall settings
- Out of memory: Increase RAM allocation
- Performance degradation: Check disk space"""
    
    # Standard Operating Procedure
    sop_content = """STANDARD OPERATING PROCEDURE (SOP)

SOP-001: Daily Operations

MORNING CHECKLIST:
1. Review system logs (06:00 AM)
2. Verify all services are running
3. Check for any alerts
4. Run backup if scheduled

OPERATIONAL TASKS:
- Monitor CPU and memory usage
- Process incoming requests
- Generate daily reports
- Respond to user tickets

EVENING TASKS:
1. Backup critical data
2. Archive old logs
3. Prepare next day briefing
4. Notify team of issues

ESCALATION PROCEDURE:
Level 1: System administrator
Level 2: Technical lead
Level 3: Director of IT"""
    
    # Create sample PDFs
    create_sample_pdf(
        "security_policy.pdf",
        "Information Security Policy",
        security_content
    )
    
    create_sample_pdf(
        "technical_manual.pdf",
        "Technical Manual - System Administration",
        manual_content
    )
    
    create_sample_pdf(
        "operations_sop.pdf",
        "Standard Operating Procedure",
        sop_content
    )
    
    print("\n✅ Sample documents created successfully!\n")


def create_directory_structure():
    """Create necessary directory structure."""
    
    print("📁 Creating directory structure...\n")
    
    directories = [
        "./uploaded_docs",
        "./chat_history",
        "./logs",
        "./chroma_db",
        "./embeddings_cache",
        "./feedback",
        "./evaluation"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created: {directory}")
    
    print("\n✅ Directory structure created!\n")


def print_setup_complete():
    """Print setup completion message."""
    
    print("=" * 60)
    print("✅ RAGX SETUP COMPLETE!")
    print("=" * 60)
    print("\n📝 NEXT STEPS:\n")
    print("1. Install Python dependencies:")
    print("   pip install -r requirements.txt\n")
    print("2. Start Ollama (in another terminal):")
    print("   ollama pull llama2")
    print("   ollama serve\n")
    print("3. Start the FastAPI backend:")
    print("   python main.py dev\n")
    print("4. Start the Streamlit frontend (in another terminal):")
    print("   streamlit run frontend/app.py\n")
    print("5. Open in browser:")
    print("   Backend: http://localhost:8000")
    print("   API Docs: http://localhost:8000/docs")
    print("   Frontend: http://localhost:8501\n")
    print("=" * 60)


if __name__ == "__main__":
    try:
        create_directory_structure()
        setup_sample_documents()
        print_setup_complete()
    except ImportError:
        print("⚠️  reportlab not installed. Install with:")
        print("   pip install reportlab\n")
        print("Creating directories without sample PDFs...")
        create_directory_structure()
        print("\nYou can manually add PDF files to ./uploaded_docs/")
    except Exception as e:
        print(f"❌ Error during setup: {str(e)}")
