"""
Hybrid Search Engine
Combines vector search, BM25, RRF, and reranking
"""
from .embeddings import EmbeddingService
from .bm25_search import BM25Search
from .rrf import ReciprocalRankFusion
from .reranker import Reranker
from .text_processor import TextProcessor
from typing import List, Dict, Optional


class HybridSearch:
    """
    Advanced hybrid search combining multiple strategies
    """
    
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.bm25_search = BM25Search()
        self.rrf = ReciprocalRankFusion(k=60)
        self.reranker = Reranker()
        self.text_processor = TextProcessor()
    
    def search(self,
               query: str,
               top_k: int = 10,
               use_bm25: bool = True,
               use_reranker: bool = True,
               vector_weight: float = 0.5,
               bm25_weight: float = 0.5,
               min_score: float = 0.0) -> List[Dict]:
        """
        Perform hybrid search
        
        Args:
            query: Search query
            top_k: Number of final results
            use_bm25: Whether to use BM25 search
            use_reranker: Whether to use cross-encoder reranking
            vector_weight: Weight for vector results
            bm25_weight: Weight for BM25 results
            min_score: Minimum rerank score threshold
            
        Returns:
            Search results sorted by relevance
        """
        try:
            query = query.strip()
            if not query:
                return []
            
            print(f"\n🔍 Hybrid Search: '{query}'")
            
            # Step 1: Vector Search (Semantic)
            print("  → Vector search...")
            vector_results = self._vector_search(query, top_k=20)
            print(f"    Found {len(vector_results)} vector results")
            
            # Step 2: BM25 Search (Lexical) - if enabled
            if use_bm25 and self.bm25_search.get_index_size() > 0:
                print("  → BM25 search...")
                bm25_results = self.bm25_search.search(query, top_k=20)
                print(f"    Found {len(bm25_results)} BM25 results")
                
                # Step 3: RRF Fusion
                print("  → Fusing results (RRF)...")
                fused_results = self.rrf.fuse(
                    vector_results, 
                    bm25_results,
                    vector_weight=vector_weight,
                    bm25_weight=bm25_weight
                )
                print(f"    Fused to {len(fused_results)} unique results")
            else:
                print("  → BM25 disabled or empty, using vector results only")
                fused_results = vector_results
            
            # Limit before reranking (save computation)
            fused_results = fused_results[:30]
            
            # Step 4: Reranking - if enabled
            if use_reranker and fused_results:
                print("  → Reranking with cross-encoder...")
                reranked_results = self.reranker.rerank(query, fused_results, top_k=top_k * 2)
                print(f"    Reranked to top {len(reranked_results)} results")
            else:
                print("  → Reranking disabled, using fused results")
                reranked_results = fused_results[:top_k * 2]
            
            # Step 5: Format and filter results
            final_results = self._format_results(reranked_results, min_score=min_score)
            
            # Return top K
            final_results = final_results[:top_k]
            
            print(f"✓ Returning {len(final_results)} final results\n")
            return final_results
            
        except Exception as e:
            print(f"✗ Hybrid search error: {e}")
            return []
    
    def _vector_search(self, query: str, top_k: int = 20) -> List[Dict]:
        """Perform vector search"""
        try:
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
                    distance = results['distances'][0][i]
                    similarity_score = max(0, (1 - distance) * 100)
                    
                    formatted_results.append({
                        'text': results['documents'][0][i],
                        'score': similarity_score,
                        'metadata': results['metadatas'][0][i],
                        'rank': i + 1
                    })
            
            return formatted_results
        except Exception as e:
            print(f"Vector search error: {e}")
            return []
    
    def _format_results(self, results: List[Dict], min_score: float = 0.0) -> List[Dict]:
        """Format results for API response"""
        formatted = []
        
        for result in results:
            # Use rerank score if available, otherwise use RRF or vector score
            relevance_score = result.get('rerank_score')
            
            if relevance_score is None:
                # Convert RRF score to 0-100 scale (approximate)
                rrf_score = result.get('rrf_score', 0)
                relevance_score = min(100, rrf_score * 1000)  # Scale up RRF
            else:
                # Cross-encoder scores are typically -10 to 10
                # Normalize to 0-100
                relevance_score = max(0, min(100, (relevance_score + 10) * 5))
            
            # Filter by minimum score
            if relevance_score < min_score:
                continue
            
            metadata = result.get('metadata', {})
            text = self.text_processor.clean_text_for_display(
                result.get('text', ''),
                max_length=300
            )
            
            formatted.append({
                'file': metadata.get('document_name', 'Unknown'),
                'page': metadata.get('page', 0),
                'text': text,
                'score': round(relevance_score, 1),
                # Debug info (optional)
                'vector_score': result.get('vector_score'),
                'bm25_score': result.get('bm25_score'),
                'rrf_score': result.get('rrf_score'),
                'rerank_score': result.get('rerank_score')
            })
        
        return formatted
    
    def get_statistics(self) -> Dict:
        """Get search engine statistics"""
        try:
            vector_stats = {
                'total_chunks': self.embedding_service.collection.count(),
            }
            bm25_stats = {
                'indexed_documents': self.bm25_search.get_index_size()
            }
            
            return {
                'vector_db': vector_stats,
                'bm25': bm25_stats,
                'hybrid_enabled': bm25_stats['indexed_documents'] > 0
            }
        except:
            return {
                'vector_db': {'total_chunks': 0},
                'bm25': {'indexed_documents': 0},
                'hybrid_enabled': False
            }
