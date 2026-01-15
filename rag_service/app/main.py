"""
FastAPI application entry point.

This is equivalent to Django's:
- urls.py (URL routing)
- wsgi.py (application server interface)
- settings.py (app configuration)
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db
from app.views import upload, query, health


# Initialize FastAPI app (like Django's INSTALLED_APPS + URL config)
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description=settings.api_description,
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc"  # ReDoc UI
)


# CORS middleware (like Django's CORS_ALLOWED_ORIGINS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers (like Django's URL patterns)
app.include_router(upload.router)
app.include_router(query.router)
app.include_router(health.router)


@app.on_event("startup")
async def startup_event():
    """
    Run on application startup.
    
    Like Django's AppConfig.ready() or management commands.
    Initializes database tables and vector store.
    """
    print("🚀 Starting RAG Document Q&A Service...")
    
    # Initialize database tables
    print("📊 Initializing database...")
    init_db()
    
    # Vector store is initialized lazily on first use
    print("🔍 Vector store ready")
    
    print("✅ Service started successfully!")
    print(f"📖 API docs available at http://{settings.api_host}:{settings.api_port}/docs")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Run on application shutdown.
    
    Clean up resources.
    """
    print("👋 Shutting down RAG service...")


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint.
    
    Provides basic API information.
    """
    return {
        "service": "RAG Document Q&A Microservice",
        "version": settings.api_version,
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "upload": "/upload",
            "query": "/query",
            "health": "/health"
        }
    }


if __name__ == "__main__":
    """
    Direct execution (development only).
    
    In production, use: uvicorn app.main:app
    """
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True  # Auto-reload on code changes (development only)
    )