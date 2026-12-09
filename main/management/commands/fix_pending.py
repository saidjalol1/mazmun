"""
Management command to fix pending documents
Re-triggers indexing for documents stuck in 'pending' status
"""
from django.core.management.base import BaseCommand
from main.models import Document
from main.tasks import start_indexing


class Command(BaseCommand):
    help = 'Fix documents stuck in pending status by re-triggering indexing'
    
    def handle(self, *args, **options):
        # Find all pending documents
        pending_docs = Document.objects.filter(status='pending')
        
        if not pending_docs.exists():
            self.stdout.write(self.style.SUCCESS('✓ No pending documents found'))
            return
        
        self.stdout.write(f'\n📋 Found {pending_docs.count()} pending document(s)\n')
        
        threads = []
        for doc in pending_docs:
            self.stdout.write(f'   🔄 Re-indexing: {doc.name}')
            thread = start_indexing(doc.id)
            threads.append(thread)
        
        # Wait for all threads to complete
        self.stdout.write(f'\n⏳ Waiting for indexing to complete...\n')
        for thread in threads:
            thread.join()
        
        self.stdout.write(self.style.SUCCESS('\n✓ All pending documents processed\n'))
        
        # Show final status
        self.stdout.write('📊 Final Status:')
        for status_code, status_name in Document.STATUS_CHOICES:
            count = Document.objects.filter(status=status_code).count()
            if count > 0:
                self.stdout.write(f'   {status_name}: {count}')
