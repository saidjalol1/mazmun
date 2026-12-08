"""
Service layer for PDF processing
Handles PDF metadata extraction and document processing
"""
import os
from PyPDF2 import PdfReader
from django.core.files.uploadedfile import UploadedFile


class PDFService:
    """
    Service for handling PDF operations
    """
    
    @staticmethod
    def extract_metadata(file_path):
        """
        Extract metadata from PDF file
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            dict: {'pages': int, 'success': bool, 'error': str}
        """
        try:
            reader = PdfReader(file_path)
            page_count = len(reader.pages)
            
            return {
                'pages': page_count,
                'success': True,
                'error': None
            }
        except Exception as e:
            return {
                'pages': 0,
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def get_file_size(uploaded_file: UploadedFile):
        """
        Get file size in bytes
        
        Args:
            uploaded_file: Django UploadedFile object
            
        Returns:
            int: File size in bytes
        """
        if hasattr(uploaded_file, 'size'):
            return uploaded_file.size
        return 0
    
    @staticmethod
    def validate_pdf(uploaded_file: UploadedFile):
        """
        Validate if uploaded file is a valid PDF
        
        Args:
            uploaded_file: Django UploadedFile object
            
        Returns:
            dict: {'valid': bool, 'error': str}
        """
    
        if not uploaded_file.name.lower().endswith('.pdf'):
            return {
                'valid': False,
                'error': 'Faqat PDF formatdagi fayllar qabul qilinadi'
            }
        
        max_size = 100 * 1024 * 1024  # 100MB
        if uploaded_file.size > max_size:
            return {
                'valid': False,
                'error': 'Fayl hajmi 100MB dan oshmasligi kerak'
            }
        
        return {
            'valid': True,
            'error': None
        }
    
    @staticmethod
    def process_document(document):
        """
        Process document: extract metadata and set to pending status
        Status will be 'ready' only after AI training (not implemented yet)
        
        Args:
            document: Document model instance
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Extract metadata
            metadata = PDFService.extract_metadata(document.file.path)
            
            if metadata['success']:
                # Update document with metadata
                document.pages = metadata['pages']
                # Set to pending - waiting for AI training
                document.mark_pending()
                return True
            else:
                # Mark as error
                document.mark_error(metadata['error'])
                return False
                
        except Exception as e:
            document.mark_error(str(e))
            return False
