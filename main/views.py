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
            
            # Start indexing in background
            document.index_for_search()
            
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
        
        # Remove from vector index first
        from .tasks import start_index_removal
        start_index_removal(document.id)
        
        # Delete from database (also deletes file)
        document.delete()
        
        return JsonResponse({}, status=204)
    except Document.DoesNotExist:
        return JsonResponse({'error': 'Hujjat topilmadi'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["POST"])
def search(request):
    """
    POST: Search in documents using hybrid search (Vector + BM25 + Reranking)
    Returns: List of search results
    """
    try:
        data = json.loads(request.body)
        query = data.get('query', '').strip()
        
        if not query:
            return JsonResponse({'error': 'Qidiruv matni kiritilmagan'}, status=400)
        
        # Perform hybrid search
        from .ai.hybrid_search import HybridSearch
        
        searcher = HybridSearch()
        results = searcher.search(
            query, 
            top_k=10,
            use_bm25=True,          # Enable BM25 lexical search
            use_reranker=True,      # Enable cross-encoder reranking
            vector_weight=0.5,      # Balance between vector and BM25
            bm25_weight=0.5,
            min_score=20.0          # Minimum relevance threshold
        )
        
        return JsonResponse(results, safe=False)
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Notoʻgʻri soʻrov formati'}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'Qidiruv xatosi: {str(e)}'}, status=500)
