"""
Retrieval service for semantic search.

Handles query embedding and vector similarity search.
"""

from typing import List, Dict
from app.core.vectorstore import vector_store


class RetrievalService:
    """
    Semantic search and retrieval service.
    
    Responsibilities:
    1. Embed user queries
    2. Search vector database
    3. Rank and return relevant chunks
    
    Like Django's search backends or query managers.
    """
    
    def __init__(self):
        """Initialize retrieval service."""
        pass
    
    def retrieve_relevant_chunks(
        self, 
        query: str, 
        top_k: int = 3
    ) -> List[Dict]:
        """
        Retrieve most relevant chunks for a query.
        
        Process:
        1. Embed the query using same model as documents
        2. Perform vector similarity search
        3. Return top-k most similar chunks
        
        Args:
            query: Natural language question
            top_k: Number of chunks to retrieve
            
        Returns:
            List of dictionaries containing chunk data and metadata
        """
        # Step 1: Generate query embedding
        query_embedding = vector_store.embed_text(query)
        
        # Step 2: Search vector database
        results = vector_store.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )
        
        # Step 3: Format results
        chunks = []
        
        if results and results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                chunk = {
                    "chunk_id": results['ids'][0][i],
                    "text": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "distance": results['distances'][0][i],
                    # Convert distance to similarity score (0-1, higher is better)
                    "similarity": 1 / (1 + results['distances'][0][i])
                }
                chunks.append(chunk)
        
        return chunks
    
    def format_context_for_llm(self, chunks: List[Dict]) -> str:
        """
        Format retrieved chunks into context string for LLM.
        
        Args:
            chunks: Retrieved chunks with metadata
            
        Returns:
            Formatted context string
        """
        if not chunks:
            return "No relevant context found."
        
        context_parts = []
        
        for i, chunk in enumerate(chunks, 1):
            context_parts.append(
                f"[Source {i} - {chunk['metadata'].get('filename', 'Unknown')}]\n"
                f"{chunk['text']}\n"
            )
        
        return "\n---\n".join(context_parts)