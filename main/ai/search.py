"""
Semantic Search Service
Handles searching through indexed documents
"""
from .embeddings import EmbeddingService
from .text_processor import TextProcessor
from typing import List, Dict


class SemanticSearch:
    """
    Service for performing semantic search
    """
    
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.text_processor = TextProcessor()
    
    def search(self, query: str, top_k: int = 10, min_score: float = 0.0) -> List[Dict]:
        """
        Perform semantic search across all indexed documents
        
        Args:
            query: Search query in Uzbek
            top_k: Number of results to return (default: 10)
            min_score: Minimum similarity score (0-100)
            
        Returns:
            List of search results:
            [
                {
                    'file': 'document.pdf',
                    'page': 12,
                    'text': 'Maosh hisoblanishi...',
                    'score': 94.5
                },
                ...
            ]
        """
        try:
            # Clean query
            query = query.strip()
            if not query:
                return []
            
            print(f"Searching for: '{query}'")
            
            # Generate query embedding
            query_embedding = self.embedding_service.encode_text(query)
            
            # Search in ChromaDB
            results = self.embedding_service.collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=top_k
            )
            
            # Format results
            formatted_results = []
            
            if results['ids'] and results['ids'][0]:
                for i in range(len(results['ids'][0])):
                    # ChromaDB returns distance (0 = perfect match, 2 = completely different)
                    # Convert to similarity score (0-100%)
                    distance = results['distances'][0][i]
                    similarity_score = max(0, (1 - distance) * 100)
                    
                    # Filter by minimum score
                    if similarity_score < min_score:
                        continue
                    
                    # Clean text for display
                    text = self.text_processor.clean_text_for_display(
                        results['documents'][0][i],
                        max_length=300
                    )
                    
                    formatted_results.append({
                        'file': results['metadatas'][0][i]['document_name'],
                        'page': results['metadatas'][0][i]['page'],
                        'text': text,
                        'score': round(similarity_score, 1)
                    })
            
            print(f"Found {len(formatted_results)} results")
            return formatted_results
            
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    def search_in_document(self, query: str, document_id: int, top_k: int = 10) -> List[Dict]:
        """
        Search only within a specific document
        
        Args:
            query: Search query
            document_id: ID of document to search in
            top_k: Number of results
            
        Returns:
            List of search results
        """
        try:
            query_embedding = self.embedding_service.encode_text(query)
            
            # Search with document filter
            results = self.embedding_service.collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=top_k,
                where={"document_id": document_id}
            )
            
            # Format results (same as general search)
            formatted_results = []
            
            if results['ids'] and results['ids'][0]:
                for i in range(len(results['ids'][0])):
                    distance = results['distances'][0][i]
                    similarity_score = max(0, (1 - distance) * 100)
                    
                    text = self.text_processor.clean_text_for_display(
                        results['documents'][0][i],
                        max_length=300
                    )
                    
                    formatted_results.append({
                        'file': results['metadatas'][0][i]['document_name'],
                        'page': results['metadatas'][0][i]['page'],
                        'text': text,
                        'score': round(similarity_score, 1)
                    })
            
            return formatted_results
            
        except Exception as e:
            print(f"Search in document error: {e}")
            return []
    
    def get_statistics(self) -> Dict:
        """
        Get search index statistics
        
        Returns:
            Dict with statistics
        """
        try:
            total_chunks = self.embedding_service.collection.count()
            
            # Get all documents
            all_data = self.embedding_service.collection.get()
            unique_docs = set()
            
            if all_data['metadatas']:
                for meta in all_data['metadatas']:
                    unique_docs.add(meta['document_id'])
            
            return {
                'total_chunks': total_chunks,
                'indexed_documents': len(unique_docs),
                'collection_name': 'documents'
            }
        except:
            return {
                'total_chunks': 0,
                'indexed_documents': 0,
                'collection_name': 'documents'
            }
