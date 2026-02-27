"""
vector_db/embeddings.py

Provides helper functions to load the sentence-transformers model
and generate embeddings for a list of text strings.
"""

from sentence_transformers import SentenceTransformer

# Module-level cache so the model is loaded only once
_model: SentenceTransformer | None = None
MODEL_NAME: str = "all-MiniLM-L6-v2"


def get_embedding_model() -> SentenceTransformer:
    """
    Load and return the SentenceTransformer model.

    The model is cached at module level so it is only loaded once
    per process, avoiding redundant disk / network IO.

    Returns:
        SentenceTransformer: Loaded sentence-transformers model.
    """
    global _model
    if _model is None:
        print(f"[embeddings] Loading model: {MODEL_NAME}")
        _model = SentenceTransformer(MODEL_NAME)
        print("[embeddings] Model loaded successfully.")
    return _model


def generate_embeddings(texts: list[str]) -> list:
    """
    Generate embeddings for a list of text strings.

    Args:
        texts (list[str]): List of input text strings to embed.

    Returns:
        list: List of embedding vectors (numpy arrays).
    """
    model = get_embedding_model()
    embeddings = model.encode(texts, show_progress_bar=False)
    return embeddings.tolist()
