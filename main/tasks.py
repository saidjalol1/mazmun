"""
Background Tasks
Handles asynchronous document processing with proper concurrency
"""
import threading
import queue
from typing import Optional
import time

# Thread-safe queue for indexing tasks
indexing_queue = queue.Queue()
bm25_rebuild_lock = threading.Lock()
bm25_needs_rebuild = threading.Event()


def index_document_async(document_id: int):
    """
    Index document in background thread
    
    Args:
        document_id: ID of document to index
    """
    from .models import Document
    from .ai.indexer import DocumentIndexer
    
    try:
        document = Document.objects.get(id=document_id)
        indexer = DocumentIndexer()
        
        # Index document (without BM25 rebuild)
        success = indexer.index_document(document, rebuild_bm25=False)
        
        if success:
            print(f"✓ Document {document_id} ({document.name}) indexed successfully")
            # Signal that BM25 needs rebuild
            bm25_needs_rebuild.set()
        else:
            print(f"✗ Document {document_id} indexing failed")
            
    except Document.DoesNotExist:
        print(f"✗ Document {document_id} not found")
    except Exception as e:
        print(f"✗ Error indexing document {document_id}: {e}")
        import traceback
        traceback.print_exc()


def bm25_rebuild_worker():
    """
    Background worker that rebuilds BM25 index when needed
    Runs in a single thread to avoid race conditions
    """
    from .ai.indexer import DocumentIndexer
    
    while True:
        # Wait for signal
        bm25_needs_rebuild.wait(timeout=5)
        
        if bm25_needs_rebuild.is_set():
            # Acquire lock to ensure only one rebuild at a time
            with bm25_rebuild_lock:
                try:
                    print("🔄 Rebuilding BM25 index...")
                    indexer = DocumentIndexer()
                    indexer._rebuild_bm25_index()
                    print("✓ BM25 index rebuilt successfully")
                except Exception as e:
                    print(f"✗ Error rebuilding BM25 index: {e}")
                finally:
                    # Clear the signal
                    bm25_needs_rebuild.clear()
                    # Sleep a bit to batch multiple uploads
                    time.sleep(2)


def start_indexing(document_id: int) -> threading.Thread:
    """
    Start indexing in a separate thread
    
    Args:
        document_id: ID of document to index
        
    Returns:
        Thread object (can be used to check status)
    """
    thread = threading.Thread(
        target=index_document_async,
        args=(document_id,),
        daemon=True,
        name=f"indexer-{document_id}"
    )
    thread.start()
    return thread


def remove_document_from_index_async(document_id: int):
    """
    Remove document from index in background
    
    Args:
        document_id: ID of document to remove
    """
    from .ai.indexer import DocumentIndexer
    
    try:
        indexer = DocumentIndexer()
        success = indexer.remove_document_from_index(document_id)
        
        if success:
            print(f"✓ Document {document_id} removed from index")
        else:
            print(f"✗ Failed to remove document {document_id} from index")
            
    except Exception as e:
        print(f"✗ Error removing document {document_id} from index: {e}")


def start_index_removal(document_id: int) -> threading.Thread:
    """
    Start index removal in a separate thread
    
    Args:
        document_id: ID of document to remove
        
    Returns:
        Thread object
    """
    thread = threading.Thread(
        target=remove_document_from_index_async,
        args=(document_id,),
        daemon=True,
        name=f"remover-{document_id}"
    )
    thread.start()
    return thread


# Start BM25 rebuild worker on import
_bm25_worker = threading.Thread(
    target=bm25_rebuild_worker,
    daemon=True,
    name="bm25-rebuild-worker"
)
_bm25_worker.start()


class IndexingThreadPool:
    """
    Thread pool for managing indexing tasks
    """
    
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
        self.active_threads = []
        self.lock = threading.Lock()
    
    def submit_indexing(self, document_id: int):
        """
        Submit indexing task to pool
        """
        with self.lock:
            # Clean up finished threads
            self.active_threads = [t for t in self.active_threads if t.is_alive()]
            
            # If pool is full, start anyway (documents will queue naturally)
            # This ensures all uploads get processed
            thread = start_indexing(document_id)
            self.active_threads.append(thread)
            
            print(f"📋 Indexing queued: Document {document_id} ({len(self.active_threads)} active threads)")
            
            return thread
    
    def wait_all(self):
        """Wait for all threads to complete"""
        for thread in self.active_threads:
            thread.join()
    
    def get_active_count(self):
        """Get number of active threads"""
        with self.lock:
            self.active_threads = [t for t in self.active_threads if t.is_alive()]
            return len(self.active_threads)


# Global thread pool instance (increased to 4 workers)
indexing_pool = IndexingThreadPool(max_workers=4)
