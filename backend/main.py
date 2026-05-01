"""FastAPI main application."""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.config import settings

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Financial Crime Intelligence & AML Investigation Platform",
    description="GraphRAG-powered platform for multi-hop financial crime investigations",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting Financial Crime GraphRAG Platform")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Groq API: {'Enabled' if settings.groq_api_key else 'Disabled (using Ollama)'}")
    logger.info(f"Ollama: {settings.ollama_base_url}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down Financial Crime GraphRAG Platform")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Financial Crime Intelligence & AML Investigation Platform",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "groq_enabled": bool(settings.groq_api_key),
        "ollama_url": settings.ollama_base_url
    }


# Include routers
from backend.api import routes_graph, routes_investigate, routes_graphrag

app.include_router(routes_graph.router)
app.include_router(routes_investigate.router)
app.include_router(routes_graphrag.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
