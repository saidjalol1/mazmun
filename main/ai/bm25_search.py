"""
BM25 Search Implementation
Lexical search for exact keyword matching
"""
from rank_bm25 import BM25Okapi
from typing import List, Dict
import pickle
import os
from django.conf import settings


class BM25Search:
    """
    BM25 (Best Matching 25) for lexical search
    Good for: exact keywords, names, numbers, specific terms
    """
    
    def __init__(self):
        self.index_path = os.path.join(settings.BASE_DIR, 'bm25_index.pkl')
        self.bm25 = None
        self.documents = []
        self.metadata = []
        self.load_index()
    
    def tokenize(self, text: str) -> List[str]:
        """
        Simple tokenization for Uzbek text
        Can be improved with stemming/lemmatization
        """
        # Remove punctuation and lowercase
        text = text.lower()
        # Simple word splitting
        words = text.split()
        # Filter out very short words (optional)
        words = [w for w in words if len(w) > 2]
        return words
    
    def build_index(self, documents: List[Dict]):
        """
        Build BM25 index from documents
        
        Args:
            documents: List of dicts with 'text' and metadata
                [{
                    'text': '...',
                    'document_id': 1,
                    'document_name': '...',
                    'page': 12,
                    'chunk_id': 0
                }, ...]
        """
        self.documents = []
        self.metadata = []
        tokenized_docs = []
        
        for doc in documents:
            text = doc.get('text', '')
            tokens = self.tokenize(text)
            
            tokenized_docs.append(tokens)
            self.documents.append(text)
            self.metadata.append({
                'document_id': doc.get('document_id'),
                'document_name': doc.get('document_name'),
                'page': doc.get('page'),
                'chunk_id': doc.get('chunk_id')
            })
        
        # Build BM25 index
        self.bm25 = BM25Okapi(tokenized_docs)
        
        # Save index
        self.save_index()
        
        print(f"BM25 index built with {len(self.documents)} documents")
    
    def search(self, query: str, top_k: int = 20) -> List[Dict]:
        """
        Search using BM25
        
        Args:
            query: Search query
            top_k: Number of results
            
        Returns:
            List of results with scores
        """
        if self.bm25 is None or not self.documents:
            return []
        
        # Tokenize query
        query_tokens = self.tokenize(query)
        
        # Get BM25 scores
        scores = self.bm25.get_scores(query_tokens)
        
        # Get top K results
        top_indices = scores.argsort()[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            if scores[idx] > 0:  # Only include non-zero scores
                results.append({
                    'text': self.documents[idx],
                    'score': float(scores[idx]),
                    'metadata': self.metadata[idx],
                    'rank': len(results) + 1
                })
        
        return results
    
    def save_index(self):
        """Save BM25 index to disk"""
        try:
            data = {
                'documents': self.documents,
                'metadata': self.metadata,
                'tokenized_docs': [self.tokenize(doc) for doc in self.documents]
            }
            with open(self.index_path, 'wb') as f:
                pickle.dump(data, f)
            print(f"BM25 index saved to {self.index_path}")
        except Exception as e:
            print(f"Error saving BM25 index: {e}")
    
    def load_index(self):
        """Load BM25 index from disk"""
        if not os.path.exists(self.index_path):
            print("No BM25 index found. Will be created on first indexing.")
            return
        
        try:
            with open(self.index_path, 'rb') as f:
                data = pickle.load(f)
            
            self.documents = data['documents']
            self.metadata = data['metadata']
            tokenized_docs = data['tokenized_docs']
            
            # Rebuild BM25 index
            if tokenized_docs:
                self.bm25 = BM25Okapi(tokenized_docs)
                print(f"BM25 index loaded with {len(self.documents)} documents")
        except Exception as e:
            print(f"Error loading BM25 index: {e}")
            self.bm25 = None
    
    def clear_index(self):
        """Clear BM25 index"""
        self.bm25 = None
        self.documents = []
        self.metadata = []
        
        if os.path.exists(self.index_path):
            os.remove(self.index_path)
            print("BM25 index cleared")
    
    def get_index_size(self) -> int:
        """Get number of documents in index"""
        return len(self.documents)
