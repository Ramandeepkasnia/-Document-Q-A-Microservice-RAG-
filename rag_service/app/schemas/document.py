"""
Pydantic schemas for request/response validation.

In Django, you'd use serializers (DRF) or forms.
In FastAPI, we use Pydantic models for automatic validation.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional


class UploadResponse(BaseModel):
    """
    Response schema for document upload.
    
    Like Django REST Framework's serializer response.
    """
    document_id: int = Field(..., description="Database ID of uploaded document")
    filename: str = Field(..., description="Original filename")
    chunk_count: int = Field(..., description="Number of chunks created")
    chunk_ids: List[str] = Field(..., description="Vector store chunk IDs")
    message: str = Field(default="Document uploaded successfully")
    
    class Config:
        json_schema_extra = {
            "example": {
                "document_id": 1,
                "filename": "research_paper.pdf",
                "chunk_count": 15,
                "chunk_ids": ["doc_1_chunk_0", "doc_1_chunk_1"],
                "message": "Document uploaded successfully"
            }
        }


class QueryRequest(BaseModel):
    """
    Request schema for Q&A query.
    
    Like Django forms or DRF serializers for input validation.
    """
    question: str = Field(
        ..., 
        min_length=3,
        max_length=500,
        description="Natural language question"
    )
    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Number of relevant chunks to retrieve"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "What are the main findings of the research?",
                "top_k": 3
            }
        }


class QueryResponse(BaseModel):
    """Response schema for Q&A query."""
    question: str = Field(..., description="Original question")
    answer: str = Field(..., description="Generated answer")
    sources: List[dict] = Field(..., description="Retrieved source chunks")
    confidence: Optional[float] = Field(None, description="Answer confidence score")
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "What are the main findings?",
                "answer": "The research found three key results...",
                "sources": [
                    {
                        "chunk_id": "doc_1_chunk_5",
                        "text": "The primary finding was...",
                        "similarity": 0.89
                    }
                ],
                "confidence": 0.85
            }
        }


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(default="healthy")
    vector_store_status: str
    database_status: str
    embedding_model: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "vector_store_status": "connected",
                "database_status": "connected",
                "embedding_model": "all-MiniLM-L6-v2"
            }
        }


class DocumentMetadata(BaseModel):
    """Document metadata schema (like Django's model serializer)."""
    id: int
    filename: str
    file_type: str
    upload_timestamp: datetime
    chunk_count: int
    
    class Config:
        from_attributes = True  