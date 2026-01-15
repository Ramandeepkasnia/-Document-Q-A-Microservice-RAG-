RAG Document Q&A Microservice
A production-ready Retrieval-Augmented Generation (RAG) microservice that enables users to upload documents and ask questions using semantic search and natural language understanding.
Selected Task: Task 1 – Document Q&A Microservice (RAG)

Overview
This microservice implements a complete RAG pipeline for document question-answering:

Users upload PDF or TXT documents
Documents are processed, chunked, and embedded into a vector database
Users ask natural language questions
The system retrieves relevant context and generates answers

The project is built with FastAPI but follows Django architectural patterns (models, views, services, utils, core) to demonstrate proficiency with both frameworks and clean architecture principles.

Architecture
RAG Pipeline Flow
Upload Document (PDF/TXT)
    ↓
Extract Text (PyPDF2 / UTF-8 decoder)
    ↓
Split into Chunks (overlap for context preservation)
    ↓
Generate Embeddings (sentence-transformers)
    ↓
Store in Vector DB (ChromaDB) + Metadata DB (SQLite)
    ↓
User Query
    ↓
Embed Query (same model)
    ↓
Semantic Search (cosine similarity)
    ↓
Retrieve Top-K Chunks
    ↓
Generate Answer (OpenAI GPT-3.5 OR fallback to showing chunks)
    ↓
Return Answer + Sources
Django-Style Structure in FastAPI
This project intentionally mirrors Django's organizational patterns:
Django PatternFastAPI ImplementationPurposemodels.pyapp/models/document.pySQLAlchemy ORM models (database schema)views.pyapp/views/*.pyAPI endpoint handlersService Layerapp/services/*.pyBusiness logic (RAG pipeline)settings.pyapp/core/config.pyConfiguration managementutils/app/utils/*.pyReusable helper functionsSerializersapp/schemas/*.pyRequest/response validation (Pydantic)
Why this structure?
It demonstrates understanding of clean architecture, separation of concerns, and the ability to apply Django patterns to FastAPI projects.

Technology Stack

Framework: FastAPI 0.104.1
Database: SQLite (SQLAlchemy ORM)
Vector Store: ChromaDB 0.4.18 (local, persistent)
Embeddings: sentence-transformers (all-MiniLM-L6-v2)
Document Processing: PyPDF2
LLM: OpenAI GPT-3.5-turbo (optional, with graceful fallback)
Python: 3.10+


Project Structure

rag_service/
├── app/
│   ├── main.py                    # FastAPI app initialization and routing
│   ├── core/
│   │   ├── config.py              # Settings and environment management
│   │   ├── database.py            # SQLAlchemy setup and session management
│   │   └── vectorstore.py         # ChromaDB initialization (singleton)
│   ├── models/
│   │   └── document.py            # Document metadata model
│   ├── schemas/
│   │   └── document.py            # Pydantic schemas for validation
│   ├── views/
│   │   ├── upload.py              # POST /upload endpoint
│   │   ├── query.py               # POST /query endpoint
│   │   └── health.py              # GET /health endpoint
│   ├── services/
│   │   ├── ingestion_service.py   # Document processing pipeline
│   │   ├── retrieval_service.py   # Vector search logic
│   │   └── llm_service.py         # Answer generation (with fallback)
│   └── utils/
│       ├── pdf_loader.py          # PDF text extraction
│       └── text_splitter.py       # Text chunking with overlap
├── requirements.txt
├── setup.sh
├── Dockerfile                      # Optional Docker configuration
├── .env.example
└── README.md

Setup Instructions
Prerequisites

Python 3.10 or higher
pip

Installation
Method 1: Automated Setup (Recommended)
bash# Clone the repository
git clone <repository-url>
cd rag_service

chmod +x setup.sh
./setup.sh

source venv/bin/activate

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
Method 2: Manual Setup
bash# Create virtual environment
python3 -m venv venv
source venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt

cp .env.example .env

mkdir -p chroma_db

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
The API will be available at: http://localhost:8000
Interactive documentation: http://localhost:8000/docs

Environment Variables
Create a .env file in the project root (or copy from .env.example):
bash# Database
DATABASE_URL=sqlite:///./rag_service.db

VECTOR_STORE_PATH=./chroma_db

EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

OPENAI_API_KEY=your_openai_api_key_here

API_HOST=0.0.0.0
API_PORT=8000

CHUNK_SIZE=500
CHUNK_OVERLAP=50
Note: The OPENAI_API_KEY is optional. If not provided, the system falls back to retrieval-only mode, showing relevant document chunks instead of generated answers.

API Endpoints
1. Health Check
GET /health
Check service status and verify all components are connected.
bashcurl http://localhost:8000/health
Response:
json{
  "status": "healthy",
  "vector_store_status": "connected (0 chunks)",
  "database_status": "connected",
  "embedding_model": "loaded (dim=384)"
}

2. Upload Document
POST /upload
Upload and process a PDF or TXT document.
bashcurl -X POST "http://localhost:8000/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@document.pdf"
Request:

file: PDF or TXT file (form-data)

Response:
json{
  "document_id": 1,
  "filename": "document.pdf",
  "chunk_count": 15,
  "chunk_ids": ["doc_1_chunk_0", "doc_1_chunk_1", "..."],
  "message": "Document uploaded and processed successfully"
}
Processing Steps:

Extract text from PDF/TXT
Split text into overlapping chunks (500 chars with 50 char overlap)
Generate embeddings using sentence-transformers
Store embeddings in ChromaDB
Save metadata to SQLite


3. Query Documents
POST /query
Ask a question about uploaded documents.
bashcurl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the main findings?",
    "top_k": 3
  }'
Request:
json{
  "question": "What are the main findings?",
  "top_k": 3
}
Response:
json{
  "question": "What are the main findings?",
  "answer": "Based on the documents, the main findings are...",
  "sources": [
    {
      "chunk_id": "doc_1_chunk_5",
      "text": "The primary finding was...",
      "filename": "document.pdf",
      "similarity": 0.8923
    }
  ],
  "confidence": 0.85
}
Parameters:

question (required): Natural language question (3-500 characters)
top_k (optional): Number of chunks to retrieve (default: 3, max: 10)

Behavior:

With OpenAI API key: Generates contextual answer using GPT-3.5
Without API key: Returns most relevant chunks with disclaimer


Testing
Using Swagger UI (Interactive)

Navigate to: http://localhost:8000/docs
Expand any endpoint
Click "Try it out"
Fill in parameters and execute

Using curl (Examples)
bash# 1. Check health
curl http://localhost:8000/health

echo "Machine learning is a subset of artificial intelligence." > test.txt

curl -X POST "http://localhost:8000/upload" \
  -F "file=@test.txt"

curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is machine learning?", "top_k": 2}'
Testing with Sample Data
bash# Create a more substantial test document
cat > ai_overview.txt << 'EOF'
Artificial Intelligence Overview

Machine learning is a subset of AI that enables systems to learn from data.
Deep learning uses neural networks with multiple layers.
Natural language processing helps computers understand human language.
Computer vision enables machines to interpret visual information.
EOF

curl -X POST "http://localhost:8000/upload" -F "file=@ai_overview.txt"
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the branches of AI mentioned?", "top_k": 3}'

Docker Support (Optional)

Docker is provided as an optional deployment method but is not required for evaluation.


Docker support is provided for deployment demonstration only.
The project is fully functional and intended to be evaluated using local Python execution.

Due to platform-specific dependency resolution issues (ChromaDB, NumPy, and system-level build tools on Windows),
Docker was not used as the primary execution method for this submission.

All core functionality (document ingestion, vector search, and query answering)
can be tested reliably using the provided local setup instructions.



Build and Run
bash# Build image
docker build -t rag-service .

docker run -p 8000:8000 \
  -v $(pwd)/chroma_db:/app/chroma_db \
  -v $(pwd)/.env:/app/.env \
  rag-service
The Docker image:

Pre-downloads the embedding model during build
Uses multi-stage build for smaller image size
Includes health check configuration


Design Decisions
Architecture

Django-style structure: Demonstrates understanding of both FastAPI and Django patterns
Service layer pattern: Business logic separated from API handlers for testability
Dependency injection: Database sessions and vector store managed cleanly

RAG Implementation

Chunk overlap: 50-character overlap preserves context across chunk boundaries
Batch embedding: All chunks embedded together for efficiency
Persistent storage: ChromaDB configured with disk persistence
Metadata tracking: SQL database tracks document-chunk relationships

LLM Integration

Graceful fallback: System fully functional without OpenAI API key
Retrieval-only mode: Shows relevant chunks when LLM unavailable
Error handling: API errors don't break the system

Database Choices

SQLite: Simple, zero-configuration, suitable for development and demonstration
ChromaDB: Local vector database, no external dependencies or API keys required

Why These Technologies?

sentence-transformers: High-quality embeddings without API costs
FastAPI: Modern, fast, automatic API documentation
Pydantic: Type-safe request/response validation
SQLAlchemy: Database-agnostic ORM for potential migration to PostgreSQL


Assumptions

Documents are primarily text-based (PDFs with extractable text, not scanned images)
Documents are in English
This is a single-user development/demonstration system
SQLite is sufficient for the scope of this assignment
Local execution is the primary evaluation method


Production Considerations
For production deployment, consider:

Database: Migrate from SQLite to PostgreSQL for concurrent access
Vector Store: Use managed service (Pinecone, Weaviate) for scalability
Authentication: Add JWT/OAuth for user management
Rate Limiting: Protect endpoints from abuse
Async Processing: Use Celery/Redis for long-running document processing
Monitoring: Add logging, metrics (Prometheus), and alerting
Caching: Cache embeddings and query results
Testing: Comprehensive unit and integration test suite


Evaluation Focus
This implementation demonstrates:

Clean Architecture: Separation of concerns following Django patterns
Production Readiness: Error handling, validation, health checks
Technical Understanding: Complete RAG pipeline from ingestion to generation
Code Quality: Type hints, documentation, consistent style
Practical Design: Graceful fallbacks, sensible defaults
Documentation: Clear setup instructions and API examples

The codebase is structured for maintainability and extensibility, showing understanding of software engineering principles beyond just making the code work.

Troubleshooting
Module not found errors
bash# Ensure you're in the project root and venv is activated
cd rag_service
source venv/bin/activate
PYTHONPATH=. uvicorn app.main:app
ChromaDB connection issues
bash# Ensure directory exists with proper permissions
mkdir -p chroma_db
chmod 755 chroma_db
OpenAI API errors
The system works without an API key. To enable GPT-powered answers, add your key to .env:
bashOPENAI_API_KEY=sk-your-key-here

License
This project is submitted as part of a technical assignment.