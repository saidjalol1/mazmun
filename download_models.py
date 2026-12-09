"""
Pre-download AI models to cache
Run this after: pip install sentence-transformers

Usage:
    python download_models.py
"""
from sentence_transformers import SentenceTransformer, CrossEncoder
import sys


def download_models():
    """Download all required models to cache"""
    
    print("=" * 70)
    print("DOWNLOADING AI MODELS")
    print("=" * 70)
    print("\nThis will download ~200MB of models and cache them locally.")
    print("Models will be saved to: ~/.cache/huggingface/\n")
    
    models = [
        {
            'name': 'Embedding Model (Multilingual)',
            'id': 'paraphrase-multilingual-MiniLM-L12-v2',
            'type': 'SentenceTransformer',
            'size': '~120MB',
            'purpose': 'Generate embeddings for semantic search'
        },
        {
            'name': 'Reranker Model (Cross-Encoder)',
            'id': 'cross-encoder/ms-marco-MiniLM-L-6-v2',
            'type': 'CrossEncoder',
            'size': '~90MB',
            'purpose': 'Rerank search results for relevance'
        }
    ]
    
    total_success = 0
    total_failed = 0
    
    for i, model_info in enumerate(models, 1):
        print(f"\n[{i}/{len(models)}] Downloading: {model_info['name']}")
        print(f"    Model ID: {model_info['id']}")
        print(f"    Size: {model_info['size']}")
        print(f"    Purpose: {model_info['purpose']}")
        print("-" * 70)
        
        try:
            if model_info['type'] == 'SentenceTransformer':
                model = SentenceTransformer(model_info['id'])
                print(f"    ✓ Downloaded successfully!")
                print(f"    ✓ Model dimensions: {model.get_sentence_embedding_dimension()}")
            elif model_info['type'] == 'CrossEncoder':
                model = CrossEncoder(model_info['id'])
                print(f"    ✓ Downloaded successfully!")
            
            total_success += 1
            
        except Exception as e:
            print(f"    ✗ Error downloading model: {e}")
            total_failed += 1
    
    # Summary
    print("\n" + "=" * 70)
    print("DOWNLOAD SUMMARY")
    print("=" * 70)
    print(f"✓ Successfully downloaded: {total_success}/{len(models)} models")
    
    if total_failed > 0:
        print(f"✗ Failed: {total_failed}/{len(models)} models")
        print("\nPlease check your internet connection and try again.")
        return False
    else:
        print("\n🎉 All models downloaded and cached successfully!")
        print("\nModels are cached in: ~/.cache/huggingface/")
        print("You won't need to download them again on this machine.")
        print("\nYou can now:")
        print("  1. Start Django server: python manage.py runserver")
        print("  2. Upload PDFs and search immediately (no wait!)")
        return True


if __name__ == '__main__':
    try:
        success = download_models()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n✗ Download cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        sys.exit(1)
