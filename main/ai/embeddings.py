"""
Embedding Service
Handles text to vector conversion using sentence transformers
"""
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
import os
from django.conf import settings


class EmbeddingService:
    """
    Service for generating embeddings and managing vector database
    """
    
    _instance = None
    _model = None
    _client = None
    _collection = None
    
    def __new__(cls):
        """Singleton pattern to load model only once"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize embedding model and ChromaDB"""
        if self._model is None:
            self._initialize()
    
    def _initialize(self):
        """Initialize model and database (called once)"""
        print("Loading embedding model...")
        
        # Load multilingual model (supports Uzbek)
        # Model size: ~120MB, will be cached after first download
        self._model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        
        # Setup ChromaDB path
        chroma_path = os.path.join(settings.BASE_DIR, 'chroma_db')
        os.makedirs(chroma_path, exist_ok=True)
        
        # Initialize ChromaDB client
        self._client = chromadb.PersistentClient(
            path=chroma_path,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection for documents
        self._collection = self._client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}  # Use cosine similarity
        )
        
        print(f"Model loaded successfully. Collection has {self._collection.count()} chunks.")
    
    @property
    def model(self):
        """Get the embedding model"""
        return self._model
    
    @property
    def collection(self):
        """Get the ChromaDB collection"""
        return self._collection
    
    def encode_text(self, text: str):
        """
        Generate embedding for a single text
        
        Args:
            text: Input text string
            
        Returns:
            numpy array of embedding (384 dimensions)
        """
        return self._model.encode(text, convert_to_numpy=True)
    
    def encode_batch(self, texts: list, show_progress: bool = True):
        """
        Generate embeddings for multiple texts (batch processing)
        
        Args:
            texts: List of text strings
            show_progress: Show progress bar
            
        Returns:
            numpy array of embeddings
        """
        return self._model.encode(
            texts,
            convert_to_numpy=True,
            show_progress_bar=show_progress,
            batch_size=32
        )
    
    def reset_collection(self):
        """Reset the entire collection (use with caution!)"""
        self._client.delete_collection("documents")
        self._collection = self._client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
        print("Collection reset successfully.")
