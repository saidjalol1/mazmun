"""
Document Indexer
Handles indexing PDFs for semantic search and BM25
"""
from .embeddings import EmbeddingService
from .text_processor import TextProcessor
from .bm25_search import BM25Search
from typing import Optional


class DocumentIndexer:
    """
    Service for indexing documents into vector database
    """
    
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.text_processor = TextProcessor()
        self.bm25_search = BM25Search()
    
    def index_document(self, document, rebuild_bm25: bool = True) -> bool:
        """
        Index a document for semantic search
        
        Process:
        1. Mark document as 'training'
        2. Extract text from PDF
        3. Split into chunks
        4. Generate embeddings
        5. Store in ChromaDB
        6. Mark document as 'ready' or 'error'
        7. Optionally rebuild BM25 index
        
        Args:
            document: Document model instance
            rebuild_bm25: Whether to rebuild BM25 index immediately (default: True)
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            print(f"Starting to index document: {document.name}")
            
            # Mark as training
            document.mark_training()
            
            # Extract and chunk text
            chunks = self.text_processor.process_document(document.file.path)
            
            if not chunks:
                document.mark_error("Fayldan matn topilmadi")
                return False
            
            print(f"Extracted {len(chunks)} chunks from {document.name}")
            
            # Generate embeddings (batch processing for efficiency)
            texts = [chunk['text'] for chunk in chunks]
            embeddings = self.embedding_service.encode_batch(texts, show_progress=True)
            
            # Prepare data for ChromaDB
            ids = [f"{document.id}_{i}" for i in range(len(chunks))]
            
            metadatas = [
                {
                    'document_id': document.id,
                    'document_name': document.name,
                    'page': chunk['page'],
                    'chunk_id': chunk['chunk_id']
                }
                for chunk in chunks
            ]
            
            # Add to ChromaDB
            self.embedding_service.collection.add(
                ids=ids,
                embeddings=embeddings.tolist(),
                documents=texts,
                metadatas=metadatas
            )
            
            print(f"Successfully indexed {len(chunks)} chunks into vector DB")
            
            # Rebuild BM25 index if requested
            if rebuild_bm25:
                print("Rebuilding BM25 index...")
                self._rebuild_bm25_index()
            else:
                print("BM25 rebuild deferred (will batch later)")
            
            # Mark as ready
            document.mark_ready()
            return True
            
        except Exception as e:
            error_msg = f"Indekslashda xatolik: {str(e)}"
            print(error_msg)
            document.mark_error(error_msg)
            return False
    
    def remove_document_from_index(self, document_id: int) -> bool:
        """
        Remove all chunks of a document from vector database and BM25
        
        Args:
            document_id: ID of document to remove
            
        Returns:
            bool: True if successful
        """
        try:
            # Get all chunk IDs for this document
            results = self.embedding_service.collection.get(
                where={"document_id": document_id}
            )
            
            if results['ids']:
                # Delete all chunks from vector DB
                self.embedding_service.collection.delete(ids=results['ids'])
                print(f"Removed {len(results['ids'])} chunks for document {document_id} from vector DB")
                
                # Rebuild BM25 index
                print("Rebuilding BM25 index...")
                self._rebuild_bm25_index()
                
                return True
            else:
                print(f"No chunks found for document {document_id}")
                return True
            
        except Exception as e:
            print(f"Error removing document from index: {e}")
            return False
    
    def _rebuild_bm25_index(self):
        """Rebuild BM25 index from all documents in vector DB"""
        try:
            # Get all documents from ChromaDB
            all_data = self.embedding_service.collection.get()
            
            if not all_data['documents']:
                print("No documents to index in BM25")
                self.bm25_search.clear_index()
                return
            
            # Prepare documents for BM25
            bm25_docs = []
            for i in range(len(all_data['documents'])):
                bm25_docs.append({
                    'text': all_data['documents'][i],
                    'document_id': all_data['metadatas'][i]['document_id'],
                    'document_name': all_data['metadatas'][i]['document_name'],
                    'page': all_data['metadatas'][i]['page'],
                    'chunk_id': all_data['metadatas'][i]['chunk_id']
                })
            
            # Build BM25 index
            self.bm25_search.build_index(bm25_docs)
            print(f"BM25 index rebuilt with {len(bm25_docs)} documents")
            
        except Exception as e:
            print(f"Error rebuilding BM25 index: {e}")
    
    def get_document_chunk_count(self, document_id: int) -> int:
        """
        Get number of chunks for a document
        
        Args:
            document_id: Document ID
            
        Returns:
            int: Number of chunks
        """
        try:
            results = self.embedding_service.collection.get(
                where={"document_id": document_id}
            )
            return len(results['ids']) if results['ids'] else 0
        except:
            return 0
    
    def reindex_document(self, document) -> bool:
        """
        Re-index a document (remove old + add new)
        
        Args:
            document: Document model instance
            
        Returns:
            bool: True if successful
        """
        # Remove old index
        self.remove_document_from_index(document.id)
        
        # Add new index
        return self.index_document(document)
