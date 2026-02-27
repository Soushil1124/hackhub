"""
vector_db/vector_store.py

Provides functions to load a saved FAISS index from disk and search
it for the top-k nearest vectors to a given query vector.

Does NOT call any LLM.
"""

import os
import numpy as np
import faiss

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH: str = os.path.join(BASE_DIR, "faiss_index.index")

# Module-level cache for the loaded index
_index: faiss.IndexFlatL2 | None = None


def load_index(index_path: str = INDEX_PATH) -> faiss.IndexFlatL2:
    """
    Load the FAISS index from disk (cached after first load).

    Args:
        index_path (str): Path to the saved .index file.

    Returns:
        faiss.IndexFlatL2: The loaded FAISS index.

    Raises:
        FileNotFoundError: If the index file does not exist.
    """
    global _index
    if _index is None:
        if not os.path.exists(index_path):
            raise FileNotFoundError(
                f"[vector_store] FAISS index not found at: {index_path}\n"
                "Run vector_db/create_vector_store.py first to build the index."
            )
        _index = faiss.read_index(index_path)
        print(f"[vector_store] FAISS index loaded ({_index.ntotal} vectors).")
    return _index


def search(query_vector: list[float], top_k: int = 5) -> list[int]:
    """
    Search the FAISS index for the top-k nearest neighbours.

    Args:
        query_vector (list[float]): A single embedding vector to search with.
        top_k (int): Number of nearest neighbours to return. Defaults to 5.

    Returns:
        list[int]: Indices of the top-k matching records in the original dataset.
    """
    index = load_index()

    # FAISS expects a 2-D float32 array with shape (n_queries, dim)
    query = np.array([query_vector], dtype=np.float32)

    distances, indices = index.search(query, top_k)

    # indices is shape (1, top_k); return the inner list
    return indices[0].tolist()
