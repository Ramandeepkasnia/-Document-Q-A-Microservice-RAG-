"""
Document ingestion service.

This is the business logic layer (like Django's service layer).
Orchestrates the entire document processing pipeline.
"""

from sqlalchemy.orm import Session
from typing import Tuple, List
import uuid

from app.models.document import Document
from app.utils.pdf_loader import PDFLoader, TXTLoader
from app.utils.text_splitter import TextSplitter
from app.core.vectorstore import vector_store


class IngestionService:
    """
    Document ingestion pipeline service.
    
    Responsibilities:
    1. Extract text from uploaded files
    2. Split text into chunks
    3. Generate embeddings
    4. Store in vector database
    5. Save metadata to SQL database
    
    This is similar to Django's service layer pattern.
    """
    
    def __init__(self, db: Session):
        """
        Initialize service with database session.
        
        Args:
            db: SQLAlchemy database session (injected dependency)
        """
        self.db = db
        self.text_splitter = TextSplitter()
    
    async def process_document(
        self, 
        filename: str, 
        file_content: bytes
    ) -> Tuple[Document, List[str]]:
        """
        Process uploaded document through full ingestion pipeline.
        
        Pipeline stages:
        1. Detect file type
        2. Extract text
        3. Split into chunks
        4. Generate embeddings
        5. Store in vector DB
        6. Save metadata to SQL DB
        
        Args:
            filename: Original filename
            file_content: Raw file bytes
            
        Returns:
            Tuple of (Document model, list of chunk IDs)
            
        Raises:
            ValueError: If file type unsupported or processing fails
        """
        file_type = self._detect_file_type(filename)
        
        text = self._extract_text(file_content, file_type)
        
        if not text or len(text.strip()) < 10:
            raise ValueError("Extracted text is too short or empty")
        
        chunks = self.text_splitter.split_text(text)
        
        if not chunks:
            raise ValueError("No chunks could be created from document")
        
        document = Document(
            filename=filename,
            file_type=file_type,
            chunk_count=len(chunks)
        )
        self.db.add(document)
        self.db.flush()  
        
        chunk_ids = self._store_chunks_in_vector_db(
            chunks=chunks,
            document_id=document.id,
            filename=filename
        )
        
        document.chunk_ids = ",".join(chunk_ids)
        
        self.db.commit()
        self.db.refresh(document)
        
        return document, chunk_ids
    
    def _detect_file_type(self, filename: str) -> str:
        """
        Detect file type from filename.
        
        Args:
            filename: Original filename
            
        Returns:
            File extension (pdf, txt, etc.)
            
        Raises:
            ValueError: If file type is unsupported
        """
        filename_lower = filename.lower()
        
        if filename_lower.endswith('.pdf'):
            return 'pdf'
        elif filename_lower.endswith('.txt'):
            return 'txt'
        else:
            raise ValueError(f"Unsupported file type. Supported: PDF, TXT")
    
    def _extract_text(self, file_content: bytes, file_type: str) -> str:
        """
        Extract text from file content.
        
        Args:
            file_content: Raw file bytes
            file_type: File extension
            
        Returns:
            Extracted text
        """
        if file_type == 'pdf':
            return PDFLoader.extract_text(file_content)
        elif file_type == 'txt':
            return TXTLoader.extract_text(file_content)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    def _store_chunks_in_vector_db(
        self,
        chunks: List[str],
        document_id: int,
        filename: str
    ) -> List[str]:
        """
        Generate embeddings and store chunks in ChromaDB.
        
        Args:
            chunks: List of text chunks
            document_id: Database ID of parent document
            filename: Original filename (for metadata)
            
        Returns:
            List of generated chunk IDs
        """
        chunk_ids = [
            f"doc_{document_id}_chunk_{i}" 
            for i in range(len(chunks))
        ]
        
        embeddings = vector_store.embed_texts(chunks)
        
        metadatas = [
            {
                "document_id": document_id,
                "filename": filename,
                "chunk_index": i,
                "chunk_id": chunk_ids[i]
            }
            for i in range(len(chunks))
        ]
        
        vector_store.collection.add(
            ids=chunk_ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas
        )
        
        return chunk_ids