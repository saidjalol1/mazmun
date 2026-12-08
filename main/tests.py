from django.test import TestCase, Client
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Document
from .services import PDFService
import os


class DocumentModelTest(TestCase):
    """Test Document model"""
    
    def test_document_creation(self):
        """Test creating a document"""
        doc = Document.objects.create(
            name='test.pdf',
            pages=10,
            status='ready',
            file_size=1024
        )
        self.assertEqual(doc.name, 'test.pdf')
        self.assertEqual(doc.pages, 10)
        self.assertEqual(doc.status, 'ready')
    
    def test_to_dict(self):
        """Test to_dict method"""
        doc = Document.objects.create(
            name='test.pdf',
            pages=10,
            status='ready'
        )
        result = doc.to_dict()
        self.assertIn('id', result)
        self.assertIn('name', result)
        self.assertIn('pages', result)
        self.assertIn('status', result)
    
    def test_mark_ready(self):
        """Test marking document as ready"""
        doc = Document.objects.create(
            name='test.pdf',
            status='pending'
        )
        doc.mark_ready()
        self.assertEqual(doc.status, 'ready')
        self.assertIsNotNone(doc.processed_at)
    
    def test_mark_training(self):
        """Test marking document as training"""
        doc = Document.objects.create(
            name='test.pdf',
            status='pending'
        )
        doc.mark_training()
        self.assertEqual(doc.status, 'training')
    
    def test_mark_pending(self):
        """Test marking document as pending"""
        doc = Document.objects.create(
            name='test.pdf',
            status='error'
        )
        doc.mark_pending()
        self.assertEqual(doc.status, 'pending')
    
    def test_mark_error(self):
        """Test marking document as error"""
        doc = Document.objects.create(
            name='test.pdf',
            status='pending'
        )
        doc.mark_error('Test error')
        self.assertEqual(doc.status, 'error')
        self.assertEqual(doc.error_message, 'Test error')


class PDFServiceTest(TestCase):
    """Test PDF service"""
    
    def test_validate_pdf_extension(self):
        """Test PDF extension validation"""
        # Mock uploaded file
        file = SimpleUploadedFile('test.txt', b'content', content_type='text/plain')
        result = PDFService.validate_pdf(file)
        self.assertFalse(result['valid'])
        self.assertIn('PDF', result['error'])
    
    def test_validate_pdf_size(self):
        """Test PDF size validation"""
        # Create large file (>100MB)
        large_content = b'x' * (101 * 1024 * 1024)
        file = SimpleUploadedFile('test.pdf', large_content, content_type='application/pdf')
        result = PDFService.validate_pdf(file)
        self.assertFalse(result['valid'])
        self.assertIn('100MB', result['error'])


class APIViewTest(TestCase):
    """Test API views"""
    
    def setUp(self):
        self.client = Client()
    
    def test_index_view(self):
        """Test index page loads"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hujjatlardan qidiruv')
    
    def test_document_list_get(self):
        """Test GET /api/documents/"""
        response = self.client.get('/api/documents/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')
    
    def test_document_list_post_no_file(self):
        """Test POST /api/documents/ without file"""
        response = self.client.post('/api/documents/')
        self.assertEqual(response.status_code, 400)
    
    def test_search_no_query(self):
        """Test search without query"""
        response = self.client.post(
            '/api/search/',
            data='{"query": ""}',
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
    
    def test_document_delete_not_found(self):
        """Test deleting non-existent document"""
        response = self.client.delete('/api/documents/9999/')
        self.assertEqual(response.status_code, 404)
