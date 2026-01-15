"""
Upload endpoint (view layer).

This is equivalent to Django's views.py.
Handles HTTP requests and delegates to service layer.
"""

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.document import UploadResponse
from app.services.ingestion_service import IngestionService


# Create router (like Django's URL patterns)
router = APIRouter(prefix="/upload", tags=["Document Upload"])


@router.post(
    "",
    response_model=UploadResponse,
    summary="Upload and process document",
    description="""
    Upload a PDF or TXT document for RAG processing.
    
    The document will be:
    1. Text extracted
    2. Split into chunks
    3. Embedded using sentence-transformers
    4. Stored in vector database
    5. Metadata saved to SQL database
    
    Supported formats: PDF, TXT
    """
)
async def upload_document(
    file: UploadFile = File(..., description="PDF or TXT file to upload"),
    db: Session = Depends(get_db)
):
    """
    Upload and process document endpoint.
    
    This view delegates all business logic to the service layer,
    similar to how Django views should delegate to service layers.
    
    Args:
        file: Uploaded file from request
        db: Database session (dependency injection)
        
    Returns:
        UploadResponse with document metadata
        
    Raises:
        HTTPException: If file processing fails
    """
    # Validate file was uploaded
    if not file:
        raise HTTPException(status_code=400, detail="No file uploaded")
    
    # Validate filename
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")
    
    try:
        # Read file content
        file_content = await file.read()
        
        if not file_content:
            raise HTTPException(status_code=400, detail="File is empty")
        
        # Delegate to service layer
        ingestion_service = IngestionService(db)
        document, chunk_ids = await ingestion_service.process_document(
            filename=file.filename,
            file_content=file_content
        )
        
        # Return response
        return UploadResponse(
            document_id=document.id,
            filename=document.filename,
            chunk_count=document.chunk_count,
            chunk_ids=chunk_ids,
            message="Document uploaded and processed successfully"
        )
        
    except ValueError as e:
        # Business logic errors (invalid file, etc.)
        raise HTTPException(status_code=400, detail=str(e))
    
    except Exception as e:
        # Unexpected errors
        raise HTTPException(
            status_code=500,
            detail=f"Error processing document: {str(e)}"
        )
    
    finally:
        # Clean up file handle
        await file.close()