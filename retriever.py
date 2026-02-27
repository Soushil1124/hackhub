"""
rag/retriever.py

Provides retrieve_context() which takes a student profile string,
generates its embedding, searches the FAISS index for the top 5
most similar college records, and returns a formatted context string.

Does NOT call any LLM or frontend code.
"""

import os
import sys
import csv

# ── Path setup so imports work regardless of cwd ─────────────────────────────
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))          # .../rag/
PROJECT_ROOT: str = os.path.dirname(BASE_DIR)                        # .../college_rag/
VECTOR_DB_DIR: str = os.path.join(PROJECT_ROOT, "vector_db")

# Add vector_db to sys.path so we can import embeddings & vector_store directly
if VECTOR_DB_DIR not in sys.path:
    sys.path.insert(0, VECTOR_DB_DIR)

from embeddings import generate_embeddings          # type: ignore
from vector_store import search                     # type: ignore

# ── Paths ─────────────────────────────────────────────────────────────────────
CSV_PATH: str = os.path.join(PROJECT_ROOT, "colleges.csv")


def _load_colleges(csv_path: str = CSV_PATH) -> list[dict]:
    """
    Load college records from the CSV file.

    Args:
        csv_path (str): Path to colleges.csv.

    Returns:
        list[dict]: List of row dictionaries.

    Raises:
        FileNotFoundError: If the CSV file is missing.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"[retriever] colleges.csv not found at: {csv_path}")

    records: list[dict] = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(dict(row))
    return records


def retrieve_context(student_profile: str, top_k: int = 5) -> str:
    """
    Retrieve the most relevant college records for a given student profile.

    Steps:
      1. Embed the student_profile string.
      2. Search the FAISS index for the top_k nearest vectors.
      3. Map returned indices back to CSV rows.
      4. Format and return results as a numbered string.

    Args:
        student_profile (str): Free-text description of the student
                               (e.g. rank, preferred branch, budget, location).
        top_k (int): Number of top matches to return. Defaults to 5.

    Returns:
        str: Formatted context string, one match per line, e.g.
             "1. IIT Bombay - Computer Science - Cutoff 100 - Fees 250000 - Mumbai"

    Raises:
        FileNotFoundError: If colleges.csv or the FAISS index is missing.
        ValueError: If student_profile is empty.
    """
    if not student_profile or not student_profile.strip():
        raise ValueError("[retriever] student_profile must be a non-empty string.")

    # 1. Embed the student profile
    embeddings = generate_embeddings([student_profile])
    query_vector: list[float] = embeddings[0]

    # 2. Search FAISS index
    indices: list[int] = search(query_vector, top_k=top_k)

    # 3. Load CSV and map indices to rows
    colleges = _load_colleges()

    results: list[str] = []
    for rank, idx in enumerate(indices, start=1):
        if idx < 0 or idx >= len(colleges):
            # FAISS can return -1 when the index has fewer than top_k items
            continue
        row = colleges[idx]
        line = (
            f"{rank}. {row.get('College', 'N/A')} - "
            f"{row.get('Branch', 'N/A')} - "
            f"Cutoff {row.get('Cutoff', 'N/A')} - "
            f"Fees {row.get('Fees', 'N/A')} - "
            f"{row.get('Location', 'N/A')}"
        )
        results.append(line)

    if not results:
        return "No matching colleges found."

    return "\n".join(results)


# ── Quick manual test ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    profile = "I scored 95 percentile and want Computer Science in a good location with low fees"
    print("[retriever] Student profile:", profile)
    print("\n[retriever] Top matches:\n")
    context = retrieve_context(profile)
    print(context)
