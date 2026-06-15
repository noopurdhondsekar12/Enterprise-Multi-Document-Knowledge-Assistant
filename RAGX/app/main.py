"""
Main FastAPI application setup.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from utils.logger import app_logger

# Create FastAPI app
app = FastAPI(
    title="RAGX - Enterprise RAG System",
    description="Production-grade Retrieval-Augmented Generation system",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    app_logger.info("RAGX application starting up")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    app_logger.info("RAGX application shutting down")

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "RAGX"
    }

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to RAGX - Enterprise RAG System",
        "docs": "/docs",
        "version": "1.0.0"
    }
