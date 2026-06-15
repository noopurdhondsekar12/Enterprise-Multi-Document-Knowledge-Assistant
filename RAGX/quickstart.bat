@echo off
REM Quick start script for RAGX on Windows

echo.
echo 🚀 RAGX Quick Start Script
echo ==========================
echo.

REM Check Python
python --version
echo ✓ Python found
echo.

REM Create virtual environment
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

echo ✓ Virtual environment ready
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo 📚 Installing dependencies...
pip install -q -r requirements.txt --no-cache-dir

echo ✓ Dependencies installed
echo.

REM Setup directories
echo 📁 Setting up directories and sample documents...
python setup.py

echo.
echo ==========================
echo ✅ SETUP COMPLETE!
echo ==========================
echo.
echo Next steps:
echo.
echo 1. Terminal 1 - Start Ollama:
echo    ollama pull llama2
echo    ollama serve
echo.
echo 2. Terminal 2 - Start FastAPI backend:
echo    venv\Scripts\activate
echo    python main.py dev
echo.
echo 3. Terminal 3 - Start Streamlit frontend:
echo    venv\Scripts\activate
echo    streamlit run frontend/app.py
echo.
echo Then open:
echo    Frontend: http://localhost:8501
echo    API Docs: http://localhost:8000/docs
echo.
pause
