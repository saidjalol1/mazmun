"""
Django management command to debug search functionality
Run: python manage.py debug_search
"""
from django.core.management.base import BaseCommand
from main.models import Document
from main.ai.search import SemanticSearch
from main.ai.embeddings import EmbeddingService


class Command(BaseCommand):
    help = 'Debug semantic search indexing and results'

    def handle(self, *args, **options):
        self.stdout.write("=" * 70)
        self.stdout.write(self.style.SUCCESS("DEBUGGING SEMANTIC SEARCH"))
        self.stdout.write("=" * 70)

        # Check all documents
        self.stdout.write("\n1. Checking Documents in Database:")
        self.stdout.write("-" * 70)
        docs = Document.objects.all()
        
        if not docs:
            self.stdout.write(self.style.ERROR("No documents found in database!"))
            return
        
        for doc in docs:
            status_color = self.style.SUCCESS if doc.status == 'ready' else self.style.WARNING
            self.stdout.write(f"ID: {doc.id}")
            self.stdout.write(f"Name: {doc.name}")
            self.stdout.write(status_color(f"Status: {doc.status}"))
            self.stdout.write(f"Pages: {doc.pages}")
            self.stdout.write("")

        # Check indexed chunks
        self.stdout.write("\n2. Checking Indexed Chunks in ChromaDB:")
        self.stdout.write("-" * 70)
        
        try:
            embeddings = EmbeddingService()
            collection = embeddings.collection
            
            total_chunks = 0
            for doc in docs:
                results = collection.get(where={"document_id": doc.id})
                chunk_count = len(results['ids']) if results['ids'] else 0
                total_chunks += chunk_count
                
                color = self.style.SUCCESS if chunk_count > 0 else self.style.ERROR
                self.stdout.write(color(f"{doc.name}: {chunk_count} chunks"))
                
                if chunk_count > 0 and chunk_count < 3:
                    self.stdout.write(f"  Preview: {results['documents'][0][:80]}...")
                self.stdout.write("")
            
            self.stdout.write(self.style.SUCCESS(f"Total chunks in database: {total_chunks}"))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error checking ChromaDB: {e}"))
            return

        # Test queries
        self.stdout.write("\n3. Testing Query: 'ma'lumot turlari'")
        self.stdout.write("-" * 70)
        
        try:
            searcher = SemanticSearch()
            results = searcher.search("ma'lumot turlari", top_k=10, min_score=0)
            
            if results:
                for i, result in enumerate(results, 1):
                    score_color = self.style.SUCCESS if result['score'] > 70 else self.style.WARNING
                    self.stdout.write(f"{i}. {result['file']} (Page {result['page']})")
                    self.stdout.write(score_color(f"   Score: {result['score']}%"))
                    self.stdout.write(f"   Text: {result['text'][:100]}...")
                    self.stdout.write("")
            else:
                self.stdout.write(self.style.ERROR("No results found!"))
        
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Search error: {e}"))

        # Test Python-specific query
        self.stdout.write("\n4. Testing Query: 'python o'zgaruvchi'")
        self.stdout.write("-" * 70)
        
        try:
            results2 = searcher.search("python o'zgaruvchi", top_k=5, min_score=0)
            
            if results2:
                for i, result in enumerate(results2, 1):
                    score_color = self.style.SUCCESS if result['score'] > 70 else self.style.WARNING
                    self.stdout.write(f"{i}. {result['file']} (Page {result['page']})")
                    self.stdout.write(score_color(f"   Score: {result['score']}%"))
                    self.stdout.write(f"   Text: {result['text'][:100]}...")
                    self.stdout.write("")
            else:
                self.stdout.write(self.style.ERROR("No results found!"))
        
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Search error: {e}"))

        # Check Python document specifically
        self.stdout.write("\n5. Detailed Check: Python Document")
        self.stdout.write("-" * 70)
        
        try:
            python_doc = Document.objects.filter(name__icontains='Python').first()
            
            if python_doc:
                self.stdout.write(self.style.SUCCESS(f"Found: {python_doc.name}"))
                self.stdout.write(f"Status: {python_doc.status}")
                self.stdout.write(f"Pages: {python_doc.pages}")
                
                results = collection.get(where={"document_id": python_doc.id})
                chunk_count = len(results['ids']) if results['ids'] else 0
                
                if chunk_count > 0:
                    self.stdout.write(self.style.SUCCESS(f"Chunks: {chunk_count}"))
                    self.stdout.write("\nFirst 2 chunks:")
                    for i in range(min(2, chunk_count)):
                        self.stdout.write(f"\n--- Chunk {i+1} (Page {results['metadatas'][i]['page']}) ---")
                        self.stdout.write(results['documents'][i][:150])
                else:
                    self.stdout.write(self.style.ERROR(f"WARNING: Python document has {chunk_count} chunks!"))
                    self.stdout.write("This document might not have been indexed properly.")
            else:
                self.stdout.write(self.style.ERROR("Python document not found!"))
        
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error: {e}"))

        # Statistics
        self.stdout.write("\n6. Search Index Statistics")
        self.stdout.write("-" * 70)
        
        try:
            stats = searcher.get_statistics()
            self.stdout.write(f"Total chunks: {stats['total_chunks']}")
            self.stdout.write(f"Indexed documents: {stats['indexed_documents']}")
            self.stdout.write(f"Collection: {stats['collection_name']}")
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error getting stats: {e}"))

        self.stdout.write("\n" + "=" * 70)
        self.stdout.write(self.style.SUCCESS("DEBUG COMPLETE"))
        self.stdout.write("=" * 70)
        
        # Recommendations
        self.stdout.write("\n📋 RECOMMENDATIONS:")
        self.stdout.write("-" * 70)
        
        not_ready = docs.filter(status__in=['pending', 'training', 'error'])
        if not_ready.exists():
            self.stdout.write(self.style.WARNING(
                f"⚠️  {not_ready.count()} document(s) not ready. Wait for indexing or check errors."
            ))
        
        if total_chunks == 0:
            self.stdout.write(self.style.ERROR(
                "❌ No chunks found! Documents need to be indexed."
            ))
        elif total_chunks < 20:
            self.stdout.write(self.style.WARNING(
                f"⚠️  Only {total_chunks} chunks found. Expected more for 4 documents."
            ))
        else:
            self.stdout.write(self.style.SUCCESS(
                f"✅ Indexing looks good! {total_chunks} chunks found."
            ))
