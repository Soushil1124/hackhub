"""
api.py  -  Single entry point for Frontend / Backend integration.

Import this file from your Flask / FastAPI / Django backend.
It exposes two clean functions:

    get_recommendations(student_data: dict) -> str
        Full RAG pipeline: retrieve + generate LLM response.

    get_colleges(student_profile: str) -> str
        Retrieval only (no LLM), returns top-5 college matches.

Usage (Flask example):
    from api import get_recommendations
    result = get_recommendations({
        "Name": "Rahul",
        "Rank": 12000,
        "Budget": 200000,
        "Preferred Location": "Karnataka",
        "Preferred Branch": "CSE"
    })
"""

import os
import sys

# ── Path setup: add all submodules to sys.path ────────────────────────────────
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))

_paths = [
    os.path.join(BASE_DIR, "rag"),
    os.path.join(BASE_DIR, "llm"),
    os.path.join(BASE_DIR, "vector_db"),
]
for _p in _paths:
    if _p not in sys.path:
        sys.path.insert(0, _p)

from retriever import retrieve_context  # type: ignore
from rag_pipeline import run_rag        # type: ignore


def get_recommendations(student_data: dict) -> str:
    """
    Full RAG pipeline for a student.

    1. Converts student_data dict into a profile text string.
    2. Retrieves top-5 matching colleges from FAISS index.
    3. Passes profile + colleges to the LLM via run_rag().
    4. Returns the LLM response string.

    Args:
        student_data (dict): Keys expected:
            - Name (str)
            - Rank (int)
            - Budget (int)         - in rupees, e.g. 200000
            - Preferred Location (str)
            - Preferred Branch (str)

    Returns:
        str: LLM recommendation text.
    """
    profile_text = _build_profile_text(student_data)
    retrieved = retrieve_context(profile_text, top_k=5)
    return run_rag(student_data, retrieved)


def get_colleges(student_profile: str, top_k: int = 5) -> str:
    """
    Retrieval only - no LLM call.

    Returns the top matching college records for a given
    free-text student profile string.

    Args:
        student_profile (str): Free-text description, e.g.
            "Rank 12000, CSE, Karnataka, budget 2 lakhs"
        top_k (int): Number of results to return. Default 5.

    Returns:
        str: Numbered list of matching colleges.
    """
    return retrieve_context(student_profile, top_k=top_k)


# ── Internal helper ───────────────────────────────────────────────────────────
def _build_profile_text(student_data: dict) -> str:
    """Convert student_data dict to a plain text search string."""
    return (
        f"Student rank {student_data.get('Rank', '')} wants "
        f"{student_data.get('Preferred Branch', '')} in "
        f"{student_data.get('Preferred Location', '')} "
        f"with budget {student_data.get('Budget', '')}"
    )


# ── Quick smoke test ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    student = {
        "Name": "Test Student",
        "Rank": 12000,
        "Budget": 200000,
        "Preferred Location": "Karnataka",
        "Preferred Branch": "CSE",
    }
    print("--- Retrieval Only ---")
    print(get_colleges(_build_profile_text(student)))
    print("\n--- Full RAG Pipeline ---")
    print(get_recommendations(student))
