"""
Text Processor
Handles PDF text extraction and chunking
"""
import fitz  # PyMuPDF
from typing import List, Dict


class TextProcessor:
    """
    Service for extracting and processing text from PDFs
    """
    
    @staticmethod
    def extract_text_from_pdf(pdf_path: str) -> List[Dict]:
        """
        Extract text from PDF page by page
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of dicts: [{'page': 1, 'text': '...'}, ...]
        """
        try:
            doc = fitz.open(pdf_path)
            pages = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                
                # Only add pages with actual text content
                if text.strip():
                    pages.append({
                        'page': page_num + 1,  # 1-indexed for user display
                        'text': text
                    })
            
            doc.close()
            
            if not pages:
                raise ValueError("PDF faylda matn topilmadi")
            
            return pages
            
        except Exception as e:
            raise Exception(f"PDF o'qishda xatolik: {str(e)}")
    
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 300, overlap: int = 50) -> List[str]:
        """
        Split text into overlapping chunks
        
        Why overlap? To avoid splitting important context.
        
        Args:
            text: Text to chunk
            chunk_size: Number of words per chunk
            overlap: Number of overlapping words between chunks
            
        Returns:
            List of text chunks
        """
        # Clean text
        text = ' '.join(text.split())  # Remove extra whitespace
        
        if not text:
            return []
        
        words = text.split()
        
        if len(words) <= chunk_size:
            return [text]
        
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            chunk = ' '.join(chunk_words)
            
            if chunk.strip():
                chunks.append(chunk)
            
            # Stop if we've processed all words
            if i + chunk_size >= len(words):
                break
        
        return chunks
    
    @staticmethod
    def process_document(pdf_path: str, chunk_size: int = 300) -> List[Dict]:
        """
        Complete pipeline: Extract text from PDF and chunk it
        
        Args:
            pdf_path: Path to PDF file
            chunk_size: Words per chunk
            
        Returns:
            List of chunks with metadata:
            [
                {
                    'page': 1,
                    'text': 'chunk text...',
                    'chunk_id': 0
                },
                ...
            ]
        """
        # Extract text page by page
        pages = TextProcessor.extract_text_from_pdf(pdf_path)
        
        all_chunks = []
        global_chunk_id = 0
        
        for page_data in pages:
            page_num = page_data['page']
            text = page_data['text']
            
            # Chunk the page text
            chunks = TextProcessor.chunk_text(text, chunk_size=chunk_size)
            
            # Add chunks with metadata
            for chunk in chunks:
                all_chunks.append({
                    'page': page_num,
                    'text': chunk,
                    'chunk_id': global_chunk_id
                })
                global_chunk_id += 1
        
        return all_chunks
    
    @staticmethod
    def clean_text_for_display(text: str, max_length: int = 300) -> str:
        """
        Clean and truncate text for display in search results
        
        Args:
            text: Raw text
            max_length: Maximum character length
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Truncate if too long
        if len(text) > max_length:
            text = text[:max_length] + '...'
        
        return text
