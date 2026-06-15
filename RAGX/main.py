"""
Main entry point for RAGX application.
"""

import sys
import uvicorn

from app.main import app
from api.routes import router
from configs.settings import settings
from utils.logger import app_logger

# Include router
app.include_router(router)

def run_server(
    host: str = settings.api_host,
    port: int = settings.api_port,
    reload: bool = settings.debug
):
    """
    Run the FastAPI server.
    
    Args:
        host: Server host
        port: Server port
        reload: Enable auto-reload on code changes
    """
    app_logger.info(f"Starting RAGX server on {host}:{port}")
    app_logger.info(f"Documentation available at http://{host}:{port}/docs")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload,
        log_level=settings.log_level.lower()
    )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "dev":
            run_server(reload=True)
        elif sys.argv[1] == "prod":
            run_server(reload=False)
        else:
            print("Usage: python main.py [dev|prod]")
    else:
        run_server()
