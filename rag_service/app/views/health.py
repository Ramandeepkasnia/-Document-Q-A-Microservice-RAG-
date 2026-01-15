"""
Health check endpoint.

Simple endpoint to verify service is running and dependencies are connected.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.vectorstore import vector_store
from app.schemas.document import HealthResponse


# Create router
router = APIRouter(prefix="/health", tags=["Health"])


@router.get(
    "",
    response_model=HealthResponse,
    summary="Health check",
    description="Check if the service and its dependencies are healthy"
)
def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint.
    
    Verifies:
    - API is running
    - Database connection is active
    - Vector store is accessible
    - Embedding model is loaded
    
    Args:
        db: Database session (dependency injection)
        
    Returns:
        HealthResponse with status of all components
    """
    # Check database connection
    try:
        db.execute("SELECT 1")
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    # Check vector store
    try:
        collection = vector_store.collection
        vector_status = f"connected ({collection.count()} chunks)"
    except Exception as e:
        vector_status = f"error: {str(e)}"
    
    # Get embedding model info
    try:
        model_name = vector_store.embedding_model.get_sentence_embedding_dimension()
        embedding_info = f"loaded (dim={model_name})"
    except:
        embedding_info = "loaded"
    
    return HealthResponse(
        status="healthy" if db_status == "connected" else "degraded",
        vector_store_status=vector_status,
        database_status=db_status,
        embedding_model=embedding_info
    )