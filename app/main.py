from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import logging
from datetime import datetime, timezone
from contextlib import asynccontextmanager

from app.routers import codes

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown."""
    # Startup
    logger.info("Starting SHIFT Code Tracker API")
    yield
    # Shutdown
    logger.info("Shutting down SHIFT Code Tracker API")


# Create FastAPI app
app = FastAPI(
    title="SHIFT Code Tracker",
    description="API for tracking Borderlands 4 SHIFT codes",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(codes.router)


@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        dict: Health status and timestamp
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "shift-code-tracker"
    }

@app.get("/config")
async def get_config():
    """
    Retrieve current application configuration.
    
    Returns:
        dict: Current configuration settings
    """
    from app.config import settings
    return settings

@app.get("/")
async def root():
    """
    Root endpoint with basic API information.
    
    Returns:
        dict: API information
    """
    return {
        "message": "SHIFT Code Tracker API",
        "version": "1.0.0",
        "description": "API for tracking Borderlands 4 SHIFT codes",
        "endpoints": {
            "health": "/health",
            "codes": "/codes",
            "refresh": "/codes/refresh",
            "docs": "/docs",
            "openapi": "/openapi.json"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
