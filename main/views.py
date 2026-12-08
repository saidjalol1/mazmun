from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import ensure_csrf_cookie
from .models import Document
from .services import PDFService
import json


# Main page view
@ensure_csrf_cookie
def index(request):
    """Render main page"""
    return render(request, 'index.html')


# API Views
@require_http_methods(["GET", "POST"])
def document_list(request):
    """
    GET: List all documents
    POST: Upload new document
    """
    if request.method == "GET":
        # List all documents
        documents = Document.objects.all()
        return JsonResponse([doc.to_dict() for doc in documents], safe=False)
    
    elif request.method == "POST":
        # Upload new document
        if 'file' not in request.FILES:
            return JsonResponse({'error': 'Fayl topilmadi'}, status=400)
        
        uploaded_file = request.FILES['file']
        
        # Validate PDF
        validation = PDFService.validate_pdf(uploaded_file)
        if not validation['valid']:
            return JsonResponse({'error': validation['error']}, status=400)
        
        try:
            # Create document
            document = Document.objects.create(
                file=uploaded_file,
                name=uploaded_file.name,
                file_size=PDFService.get_file_size(uploaded_file),
                status='pending'  # Default: waiting for AI training
            )
            
            # Process document (extract metadata)
            PDFService.process_document(document)
            
            return JsonResponse(document.to_dict(), status=201)
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["DELETE"])
def document_detail(request, pk):
    """
    DELETE: Delete document
    """
    try:
        document = Document.objects.get(pk=pk)
        document.delete()
        return JsonResponse({}, status=204)
    except Document.DoesNotExist:
        return JsonResponse({'error': 'Hujjat topilmadi'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["POST"])
def search(request):
    """
    POST: Search in documents
    Returns: List of search results
    """
    try:
        data = json.loads(request.body)
        query = data.get('query', '').strip()
        
        if not query:
            return JsonResponse({'error': 'Qidiruv matni kiritilmagan'}, status=400)
        
        # TODO: Implement semantic search with AI
        # For now, return empty results
        results = []
        
        return JsonResponse(results, safe=False)
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Notoʻgʻri soʻrov formati'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
