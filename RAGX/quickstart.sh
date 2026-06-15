#!/bin/bash
# Quick start script for RAGX

set -e

echo "🚀 RAGX Quick Start Script"
echo "=========================="
echo ""

# Check Python version
python_version=$(python --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ""
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "✓ Virtual environment created"

# Install dependencies
echo ""
echo "📚 Installing dependencies..."
source venv/bin/activate
pip install -q -r requirements.txt --no-cache-dir

echo "✓ Dependencies installed"

# Setup directories and samples
echo ""
echo "📁 Setting up directories and sample documents..."
python setup.py

echo ""
echo "=========================="
echo "✅ SETUP COMPLETE!"
echo "=========================="
echo ""
echo "Next steps:"
echo ""
echo "1. Terminal 1 - Start Ollama:"
echo "   ollama pull llama2"
echo "   ollama serve"
echo ""
echo "2. Terminal 2 - Start FastAPI backend:"
echo "   source venv/bin/activate"
echo "   python main.py dev"
echo ""
echo "3. Terminal 3 - Start Streamlit frontend:"
echo "   source venv/bin/activate"
echo "   streamlit run frontend/app.py"
echo ""
echo "Then open:"
echo "   Frontend: http://localhost:8501"
echo "   API Docs: http://localhost:8000/docs"
echo ""
