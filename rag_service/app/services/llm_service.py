"""
LLM integration service for answer generation.

Handles interaction with OpenAI API or provides fallback responses.
"""

from typing import List, Dict, Optional
import openai
from app.core.config import settings


class LLMService:
    """
    Large Language Model service for answer generation.
    
    Responsibilities:
    1. Generate answers from context + query
    2. Handle API errors gracefully
    3. Provide fallback responses if API unavailable
    
    Like Django's email backend or external API integrations.
    """
    
    def __init__(self):
        """Initialize LLM service with API key if available."""
        self.has_api_key = bool(settings.openai_api_key)
        
        if self.has_api_key:
            openai.api_key = settings.openai_api_key
    
    async def generate_answer(
        self,
        question: str,
        context: str,
        chunks: List[Dict]
    ) -> str:
        """
        Generate answer using LLM or fallback method.
        
        Args:
            question: User's question
            context: Retrieved context from vector DB
            chunks: Raw chunk data (for fallback)
            
        Returns:
            Generated answer
        """
        if self.has_api_key:
            try:
                return await self._generate_with_openai(question, context)
            except Exception as e:
                print(f"OpenAI API error: {e}")
                return self._generate_fallback_answer(question, chunks)
        else:
            return self._generate_fallback_answer(question, chunks)
    
    async def _generate_with_openai(
        self,
        question: str,
        context: str
    ) -> str:
        """
        Generate answer using OpenAI GPT.
        
        Args:
            question: User's question
            context: Retrieved context
            
        Returns:
            Generated answer
        """
        
        prompt = f"""You are a helpful assistant that answers questions based on the provided context.

Context:
{context}

Question: {question}

Instructions:
- Answer the question using ONLY the information from the context above
- If the context doesn't contain enough information, say so
- Be concise and accurate
- Cite which source(s) you used if relevant

Answer:"""
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant that answers questions based on provided context."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        answer = response.choices[0].message.content.strip()
        return answer
    
    def _generate_fallback_answer(
        self,
        question: str,
        chunks: List[Dict]
    ) -> str:
        """
        Generate fallback answer without LLM API.
        
        Strategy:
        - Return most relevant chunk with disclaimer
        - Show that retrieval is working even without LLM
        
        Args:
            question: User's question
            chunks: Retrieved chunks
            
        Returns:
            Fallback answer
        """
        if not chunks:
            return (
                "I couldn't find any relevant information to answer your question. "
                "Please try rephrasing or upload relevant documents."
            )
        
        
        top_chunk = chunks[0]
        
        answer = (
            f"[Note: Using retrieval-only mode - OpenAI API key not configured]\n\n"
            f"Based on the most relevant section from '{top_chunk['metadata'].get('filename', 'uploaded document')}':\n\n"
            f"{top_chunk['text'][:500]}{'...' if len(top_chunk['text']) > 500 else ''}\n\n"
            f"(Similarity score: {top_chunk['similarity']:.2%})"
        )
        
        return answer