"""
Reciprocal Rank Fusion (RRF)
Combines results from multiple ranking systems
"""
from typing import List, Dict
from collections import defaultdict


class ReciprocalRankFusion:
    """
    RRF: Combines rankings from different search systems
    
    Formula: RRF_score = sum(1 / (k + rank_i))
    where k is a constant (typically 60)
    """
    
    def __init__(self, k: int = 60):
        """
        Args:
            k: Constant for RRF formula (default: 60)
        """
        self.k = k
    
    def fuse(self, 
             vector_results: List[Dict], 
             bm25_results: List[Dict],
             vector_weight: float = 0.5,
             bm25_weight: float = 0.5) -> List[Dict]:
        """
        Fuse results from vector and BM25 search
        
        Args:
            vector_results: Results from vector search
            bm25_results: Results from BM25 search
            vector_weight: Weight for vector results (0-1)
            bm25_weight: Weight for BM25 results (0-1)
            
        Returns:
            Fused results sorted by RRF score
        """
        # Create unique key for each document chunk
        def get_key(result):
            meta = result.get('metadata', {})
            return f"{meta.get('document_id')}_{meta.get('page')}_{meta.get('chunk_id')}"
        
        # Calculate RRF scores
        rrf_scores = defaultdict(lambda: {'score': 0, 'data': None})
        
        # Process vector results
        for rank, result in enumerate(vector_results, start=1):
            key = get_key(result)
            rrf_score = vector_weight / (self.k + rank)
            rrf_scores[key]['score'] += rrf_score
            rrf_scores[key]['data'] = result
            rrf_scores[key]['vector_rank'] = rank
            rrf_scores[key]['vector_score'] = result.get('score', 0)
        
        # Process BM25 results
        for rank, result in enumerate(bm25_results, start=1):
            key = get_key(result)
            rrf_score = bm25_weight / (self.k + rank)
            rrf_scores[key]['score'] += rrf_score
            
            # If not seen in vector results, add it
            if rrf_scores[key]['data'] is None:
                rrf_scores[key]['data'] = result
            
            rrf_scores[key]['bm25_rank'] = rank
            rrf_scores[key]['bm25_score'] = result.get('score', 0)
        
        # Sort by RRF score
        fused_results = []
        for key, value in sorted(rrf_scores.items(), 
                                key=lambda x: x[1]['score'], 
                                reverse=True):
            result = value['data']
            result['rrf_score'] = value['score']
            result['vector_rank'] = value.get('vector_rank', None)
            result['bm25_rank'] = value.get('bm25_rank', None)
            result['vector_score'] = value.get('vector_score', None)
            result['bm25_score'] = value.get('bm25_score', None)
            fused_results.append(result)
        
        return fused_results
    
    def fuse_multiple(self, 
                     results_list: List[List[Dict]], 
                     weights: List[float] = None) -> List[Dict]:
        """
        Fuse results from multiple ranking systems
        
        Args:
            results_list: List of result lists
            weights: Weights for each result list
            
        Returns:
            Fused results
        """
        if weights is None:
            weights = [1.0] * len(results_list)
        
        if len(weights) != len(results_list):
            raise ValueError("Number of weights must match number of result lists")
        
        def get_key(result):
            meta = result.get('metadata', {})
            return f"{meta.get('document_id')}_{meta.get('page')}_{meta.get('chunk_id')}"
        
        rrf_scores = defaultdict(lambda: {'score': 0, 'data': None})
        
        for weight, results in zip(weights, results_list):
            for rank, result in enumerate(results, start=1):
                key = get_key(result)
                rrf_score = weight / (self.k + rank)
                rrf_scores[key]['score'] += rrf_score
                
                if rrf_scores[key]['data'] is None:
                    rrf_scores[key]['data'] = result
        
        # Sort by RRF score
        fused_results = []
        for key, value in sorted(rrf_scores.items(), 
                                key=lambda x: x[1]['score'], 
                                reverse=True):
            result = value['data']
            result['rrf_score'] = value['score']
            fused_results.append(result)
        
        return fused_results
