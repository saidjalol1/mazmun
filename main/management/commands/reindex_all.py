"""
Management command to re-index all documents
Useful after adding BM25 or upgrading search
"""
from django.core.management.base import BaseCommand
from main.models import Document
from main.ai.indexer import DocumentIndexer


class Command(BaseCommand):
    help = 'Re-index all documents for hybrid search (Vector + BM25)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force re-index even if status is ready',
        )

    def handle(self, *args, **options):
        self.stdout.write("=" * 70)
        self.stdout.write(self.style.SUCCESS("RE-INDEXING ALL DOCUMENTS"))
        self.stdout.write("=" * 70)

        force = options['force']
        
        # Get documents to re-index
        if force:
            docs = Document.objects.all()
            self.stdout.write(f"Force mode: Re-indexing ALL {docs.count()} documents")
        else:
            docs = Document.objects.filter(status='ready')
            self.stdout.write(f"Re-indexing {docs.count()} ready documents")
        
        if not docs.exists():
            self.stdout.write(self.style.WARNING("No documents to re-index"))
            return
        
        indexer = DocumentIndexer()
        
        success_count = 0
        error_count = 0
        
        for i, doc in enumerate(docs, 1):
            self.stdout.write(f"\n[{i}/{docs.count()}] Processing: {doc.name}")
            
            try:
                # Mark as pending
                doc.status = 'pending'
                doc.save()
                
                # Re-index
                result = indexer.index_document(doc)
                
                if result:
                    success_count += 1
                    self.stdout.write(self.style.SUCCESS(f"  ✓ Success"))
                else:
                    error_count += 1
                    self.stdout.write(self.style.ERROR(f"  ✗ Failed"))
                    
            except Exception as e:
                error_count += 1
                self.stdout.write(self.style.ERROR(f"  ✗ Error: {e}"))
        
        # Summary
        self.stdout.write("\n" + "=" * 70)
        self.stdout.write(self.style.SUCCESS(f"✓ Successfully re-indexed: {success_count}"))
        
        if error_count > 0:
            self.stdout.write(self.style.ERROR(f"✗ Failed: {error_count}"))
        
        self.stdout.write("=" * 70)
        
        # Statistics
        try:
            from main.ai.hybrid_search import HybridSearch
            searcher = HybridSearch()
            stats = searcher.get_statistics()
            
            self.stdout.write("\n📊 Search Index Statistics:")
            self.stdout.write(f"  Vector DB chunks: {stats['vector_db']['total_chunks']}")
            self.stdout.write(f"  BM25 documents: {stats['bm25']['indexed_documents']}")
            self.stdout.write(f"  Hybrid enabled: {stats['hybrid_enabled']}")
            
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"Could not get statistics: {e}"))
