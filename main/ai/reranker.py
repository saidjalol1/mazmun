"""
Cross-Encoder Reranker
Reorders results based on query-document relevance
"""
from sentence_transformers import CrossEncoder
from typing import List, Dict


class Reranker:
    """
    Cross-encoder reranking model
    Evaluates query-document pairs together (not separately like embeddings)
    """
    
    _instance = None
    _model = None
    
    def __new__(cls):
        """Singleton pattern"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize reranker model"""
        if self._model is None:
            self._initialize()
    
    def _initialize(self):
        """Load cross-encoder model"""
        print("Loading reranker model...")
        
        # Use multilingual cross-encoder
        # Model: ~600MB, supports multiple languages including Uzbek
        self._model = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
        
        print("Reranker model loaded successfully")
    
    @property
    def model(self):
        """Get the reranker model"""
        return self._model
    
    def rerank(self, query: str, results: List[Dict], top_k: int = 10) -> List[Dict]:
        """
        Rerank results using cross-encoder
        
        Args:
            query: Search query
            results: List of search results
            top_k: Number of top results to return
            
        Returns:
            Reranked results
        """
        if not results:
            return []
        
        # Prepare query-document pairs
        pairs = []
        for result in results:
            text = result.get('text', '')
            pairs.append([query, text])
        
        # Get relevance scores from cross-encoder
        scores = self._model.predict(pairs)
        
        # Add rerank scores to results
        for result, score in zip(results, scores):
            result['rerank_score'] = float(score)
        
        # Sort by rerank score
        reranked = sorted(results, key=lambda x: x['rerank_score'], reverse=True)
        
        # Return top K
        return reranked[:top_k]
    
    def score_pair(self, query: str, text: str) -> float:
        """
        Score a single query-document pair
        
        Args:
            query: Search query
            text: Document text
            
        Returns:
            Relevance score
        """
        score = self._model.predict([[query, text]])[0]
        return float(score)
