"""
vector_db/create_vector_store.py

Reads colleges.csv, converts each row into a descriptive text string,
generates embeddings, builds a FAISS index, and saves it to disk.

Run this script once to build the vector store before using the RAG system.
"""

import os
import csv
import numpy as np
import faiss

from embeddings import generate_embeddings

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))
CSV_PATH: str = os.path.join(BASE_DIR, "..", "colleges.csv")
INDEX_PATH: str = os.path.join(BASE_DIR, "faiss_index.index")


def load_colleges(csv_path: str) -> list[dict]:
    """
    Load college records from a CSV file.

    Args:
        csv_path (str): Absolute or relative path to colleges.csv.

    Returns:
        list[dict]: List of row dictionaries keyed by CSV column names.
    """
    records: list[dict] = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(dict(row))
    print(f"[create_vector_store] Loaded {len(records)} college records.")
    return records


def row_to_text(row: dict) -> str:
    """
    Convert a single CSV row dictionary into a descriptive text string.

    Args:
        row (dict): A dictionary representing one college record.

    Returns:
        str: Human-readable description of the college record.
    """
    return (
        f"College: {row.get('College', '')}, "
        f"Branch: {row.get('Branch', '')}, "
        f"Cutoff: {row.get('Cutoff', '')}, "
        f"Fees: {row.get('Fees', '')}, "
        f"Location: {row.get('Location', '')}, "
        f"NIRF Rank: {row.get('NIRF Rank', '')}"
    )


def build_faiss_index(embeddings: list) -> faiss.IndexFlatL2:
    """
    Build a FAISS flat L2 index from a list of embedding vectors.

    Args:
        embeddings (list): List of embedding vectors (each a list of floats).

    Returns:
        faiss.IndexFlatL2: Populated FAISS index.
    """
    vectors = np.array(embeddings, dtype=np.float32)
    dimension = vectors.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(vectors)
    print(f"[create_vector_store] FAISS index built with {index.ntotal} vectors (dim={dimension}).")
    return index


def save_index(index: faiss.IndexFlatL2, index_path: str) -> None:
    """
    Save a FAISS index to disk.

    Args:
        index (faiss.IndexFlatL2): The FAISS index to save.
        index_path (str): File path where the index will be written.
    """
    faiss.write_index(index, index_path)
    print(f"[create_vector_store] Index saved to: {index_path}")


def main() -> None:
    """
    End-to-end pipeline: load CSV → build texts → embed → index → save.
    """
    # 1. Load data
    records = load_colleges(CSV_PATH)

    # 2. Convert rows to text
    texts: list[str] = [row_to_text(row) for row in records]
    print("[create_vector_store] Sample text:", texts[0])

    # 3. Generate embeddings
    print("[create_vector_store] Generating embeddings...")
    embeddings = generate_embeddings(texts)

    # 4. Build FAISS index
    index = build_faiss_index(embeddings)

    # 5. Save index
    save_index(index, INDEX_PATH)
    print("[create_vector_store] Done! Vector store created successfully.")


if __name__ == "__main__":
    main()
