"""
Query endpoint (view layer).

Handles Q&A queries using RAG pipeline.
"""

from fastapi import APIRouter, HTTPException

from app.schemas.document import QueryRequest, QueryResponse
from app.services.retrieval_service import RetrievalService
from app.services.llm_service import LLMService


# Create router
router = APIRouter(prefix="/query", tags=["Q&A"])


@router.post(
    "",
    response_model=QueryResponse,
    summary="Ask a question",
    description="""
    Ask a natural language question about uploaded documents.
    
    The system will:
    1. Embed your question
    2. Search for relevant document chunks
    3. Generate an answer using LLM (or show relevant chunks)
    
    Returns the answer along with source chunks used.
    """
)
async def query_documents(request: QueryRequest):
    """
    Query endpoint for document Q&A.
    
    This demonstrates the full RAG pipeline:
    1. Retrieval: Find relevant chunks via vector search
    2. Augmentation: Format context for LLM
    3. Generation: Generate answer using LLM
    
    Args:
        request: Query request with question and parameters
        
    Returns:
        QueryResponse with answer and sources
        
    Raises:
        HTTPException: If query processing fails
    """
    try:
        # Step 1: Retrieve relevant chunks
        retrieval_service = RetrievalService()
        chunks = retrieval_service.retrieve_relevant_chunks(
            query=request.question,
            top_k=request.top_k
        )
        
        if not chunks:
            return QueryResponse(
                question=request.question,
                answer="I couldn't find any relevant information in the uploaded documents. Please try a different question or upload relevant documents.",
                sources=[],
                confidence=0.0
            )
        
        # Step 2: Format context for LLM
        context = retrieval_service.format_context_for_llm(chunks)
        
        # Step 3: Generate answer
        llm_service = LLMService()
        answer = await llm_service.generate_answer(
            question=request.question,
            context=context,
            chunks=chunks
        )
        
        # Step 4: Format sources for response
        sources = [
            {
                "chunk_id": chunk["chunk_id"],
                "text": chunk["text"][:200] + "..." if len(chunk["text"]) > 200 else chunk["text"],
                "filename": chunk["metadata"].get("filename", "Unknown"),
                "similarity": round(chunk["similarity"], 4)
            }
            for chunk in chunks
        ]
        
        # Calculate average confidence from similarity scores
        avg_confidence = sum(chunk["similarity"] for chunk in chunks) / len(chunks)
        
        return QueryResponse(
            question=request.question,
            answer=answer,
            sources=sources,
            confidence=round(avg_confidence, 4)
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )