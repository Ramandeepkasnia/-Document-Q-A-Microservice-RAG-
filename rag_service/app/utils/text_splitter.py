"""
Text chunking utilities for RAG.

Implements intelligent text splitting with overlap
to preserve context across chunks.
"""

from typing import List
from app.core.config import settings


class TextSplitter:
    """
    Text chunking utility for RAG systems.
    
    Splits long documents into smaller chunks with overlap
    to maintain context. Similar to Django's pagination utilities.
    """
    
    def __init__(
        self, 
        chunk_size: int = None, 
        chunk_overlap: int = None,
        separator: str = "\n\n"
    ):
        """
        Initialize text splitter.
        
        Args:
            chunk_size: Maximum characters per chunk
            chunk_overlap: Overlap between consecutive chunks
            separator: Primary separator for splitting
        """
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap
        self.separator = separator
    
    def split_text(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks.
        
        Strategy:
        1. Try splitting by paragraphs first (separator)
        2. If chunks are too large, split by sentences
        3. Ensure overlap between chunks for context
        
        Args:
            text: Input text to split
            
        Returns:
            List of text chunks
        """
        if not text or not text.strip():
            return []
        
        # Clean text
        text = text.strip()
        
        # If text is smaller than chunk size, return as-is
        if len(text) <= self.chunk_size:
            return [text]
        
        chunks = []
        
        # Split by separator first (e.g., paragraphs)
        sections = text.split(self.separator)
        
        current_chunk = ""
        
        for section in sections:
            section = section.strip()
            if not section:
                continue
            
            # If adding this section exceeds chunk size
            if len(current_chunk) + len(section) + len(self.separator) > self.chunk_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    
                    # Add overlap from end of current chunk
                    overlap_text = self._get_overlap(current_chunk)
                    current_chunk = overlap_text + section
                else:
                    # Section itself is too large, split it
                    if len(section) > self.chunk_size:
                        sub_chunks = self._split_large_section(section)
                        chunks.extend(sub_chunks[:-1])
                        current_chunk = sub_chunks[-1] if sub_chunks else ""
                    else:
                        current_chunk = section
            else:
                # Add section to current chunk
                if current_chunk:
                    current_chunk += self.separator + section
                else:
                    current_chunk = section
        
        # Add final chunk
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _get_overlap(self, text: str) -> str:
        """
        Get overlap text from end of chunk.
        
        Args:
            text: Source text
            
        Returns:
            Last chunk_overlap characters with complete words
        """
        if len(text) <= self.chunk_overlap:
            return text
        
        # Get last chunk_overlap characters
        overlap = text[-self.chunk_overlap:]
        
        # Find first space to avoid cutting words
        first_space = overlap.find(' ')
        if first_space > 0:
            overlap = overlap[first_space:].strip()
        
        return overlap + " "
    
    def _split_large_section(self, section: str) -> List[str]:
        """
        Split a section that's larger than chunk_size.
        
        Args:
            section: Large text section
            
        Returns:
            List of chunks
        """
        chunks = []
        
        # Split by sentences (simple approach)
        sentences = section.replace('. ', '.|').split('|')
        
        current_chunk = ""
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) > self.chunk_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    overlap = self._get_overlap(current_chunk)
                    current_chunk = overlap + sentence
                else:
                    # Even single sentence is too large, hard split
                    chunks.append(sentence[:self.chunk_size])
                    current_chunk = sentence[self.chunk_size:]
            else:
                current_chunk += sentence
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks