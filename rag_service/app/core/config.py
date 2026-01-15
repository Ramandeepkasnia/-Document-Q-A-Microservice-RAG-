from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    database_url: str = "sqlite:///./rag_service.db"
    
    vector_store_path: str = "./chroma_db"
    
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    openai_api_key: Optional[str] = None
    
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    chunk_size: int = 500
    chunk_overlap: int = 50
    
    api_title: str = "RAG Document Q&A Service"
    api_version: str = "1.0.0"
    api_description: str = """
    Production-ready RAG microservice for document Q&A.
    
    Features:
    - PDF/TXT document ingestion
    - Vector-based semantic search
    - LLM-powered answer generation
    """
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()