"""
Database models for document metadata.

This is structured exactly like Django models.py.
We use SQLAlchemy ORM instead of Django ORM, but the pattern is identical.
"""

from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime

from app.core.database import Base


class Document(Base):
    """
    Document metadata model.
    
    Stores metadata about uploaded documents.
    Equivalent to a Django model with these fields.
    
    Attributes:
        id: Primary key
        filename: Original filename
        file_type: File extension (pdf, txt, etc.)
        upload_timestamp: When the document was uploaded
        chunk_count: Number of chunks created from this document
        chunk_ids: Comma-separated list of chunk IDs in vector store
    """
    
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    
    filename = Column(String(255), nullable=False, index=True)
    file_type = Column(String(10), nullable=False)
    
    upload_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    
    chunk_count = Column(Integer, default=0)
    chunk_ids = Column(Text, nullable=True) 
    def __repr__(self):
        """String representation (like Django's __str__ method)."""
        return f"<Document(id={self.id}, filename={self.filename})>"
    
    def to_dict(self):
        """
        Convert model to dictionary.
        
        Similar to Django's model_to_dict() or serializers.
        """
        return {
            "id": self.id,
            "filename": self.filename,
            "file_type": self.file_type,
            "upload_timestamp": self.upload_timestamp.isoformat(),
            "chunk_count": self.chunk_count,
            "chunk_ids": self.chunk_ids.split(",") if self.chunk_ids else []
        }