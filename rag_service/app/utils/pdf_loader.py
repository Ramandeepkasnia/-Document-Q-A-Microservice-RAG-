"""
PDF text extraction utilities.

Like Django's utilities, this contains reusable helper functions
that don't belong in models, views, or services.
"""

import PyPDF2
from io import BytesIO
from typing import Optional


class PDFLoader:
    """
    PDF text extraction handler.
    
    Encapsulates PDF processing logic to keep it separate
    from business logic (service layer).
    """
    
    @staticmethod
    def extract_text(file_content: bytes) -> str:
        """
        Extract text from PDF file content.
        
        Args:
            file_content: Raw PDF bytes
            
        Returns:
            Extracted text as string
            
        Raises:
            ValueError: If PDF is invalid or cannot be read
        """
        try:
            # Create file-like object from bytes
            pdf_file = BytesIO(file_content)
            
            # Initialize PDF reader
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            # Extract text from all pages
            text_parts = []
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text.strip():  # Only add non-empty pages
                        text_parts.append(page_text)
                except Exception as e:
                    # Log warning but continue with other pages
                    print(f"Warning: Could not extract text from page {page_num}: {e}")
            
            if not text_parts:
                raise ValueError("No text could be extracted from PDF")
            
            # Join all pages with double newline
            full_text = "\n\n".join(text_parts)
            
            return full_text
            
        except PyPDF2.errors.PdfReadError as e:
            raise ValueError(f"Invalid or corrupted PDF file: {e}")
        except Exception as e:
            raise ValueError(f"Error processing PDF: {e}")
    
    @staticmethod
    def validate_pdf(file_content: bytes) -> bool:
        """
        Validate if file is a valid PDF.
        
        Args:
            file_content: Raw file bytes
            
        Returns:
            True if valid PDF, False otherwise
        """
        try:
            pdf_file = BytesIO(file_content)
            PyPDF2.PdfReader(pdf_file)
            return True
        except:
            return False


class TXTLoader:
    """Text file loader for .txt files."""
    
    @staticmethod
    def extract_text(file_content: bytes, encoding: str = 'utf-8') -> str:
        """
        Extract text from TXT file.
        
        Args:
            file_content: Raw file bytes
            encoding: Text encoding (default: utf-8)
            
        Returns:
            Decoded text
        """
        try:
            return file_content.decode(encoding)
        except UnicodeDecodeError:
            # Try common fallback encodings
            for enc in ['latin-1', 'cp1252', 'iso-8859-1']:
                try:
                    return file_content.decode(enc)
                except:
                    continue
            raise ValueError("Could not decode text file with any known encoding")