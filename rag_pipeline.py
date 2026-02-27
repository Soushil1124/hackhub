"""
rag/rag_pipeline.py

Orchestrates the full RAG pipeline:
  1. Build a prompt from student data + retrieved college context.
  2. Send prompt to the LLM.
  3. Return the LLM response.

Does NOT call the frontend or handle retrieval — those happen upstream.
"""

import os
import sys

# ── Path setup ────────────────────────────────────────────────────────────────
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))   # .../rag/
PROJECT_ROOT: str = os.path.dirname(BASE_DIR)                # .../college_rag/
LLM_DIR: str = os.path.join(PROJECT_ROOT, "llm")

if LLM_DIR not in sys.path:
    sys.path.insert(0, LLM_DIR)

from prompt_builder import get_prompt        # type: ignore
from llm_handler import generate_response    # type: ignore


def run_rag(student_data: dict, retrieved_colleges: str) -> str:
    """
    Run the full RAG pipeline for a given student profile.

    Steps:
        1. Generate a structured LLM prompt using student_data and
           retrieved_colleges context.
        2. Send the prompt to the LLM via generate_response().
        3. Return the LLM's recommendation text.

    Args:
        student_data (dict): Student profile data, e.g.:
            {
                "Name": "Rahul",
                "Rank": 5000,
                "Preferred Branch": "Computer Science",
                "Budget": 200000,
                "Preferred Location": "South India"
            }
        retrieved_colleges (str): Formatted string of top matching colleges
            returned by retrieve_context() from rag/retriever.py.

    Returns:
        str: LLM-generated college recommendation text.
    """
    # Step 1 – Build the prompt
    prompt: str = get_prompt(student_data, retrieved_colleges)
    print("[rag_pipeline] Prompt generated.")

    # Step 2 – Send to LLM
    response: str = generate_response(prompt)
    print("[rag_pipeline] Response received from LLM.")

    # Step 3 – Return result
    return response


# ── Quick manual test ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Add vector_db and rag dirs to path
    VECTOR_DB_DIR = os.path.join(PROJECT_ROOT, "vector_db")
    RAG_DIR = os.path.join(PROJECT_ROOT, "rag")
    for _p in [VECTOR_DB_DIR, RAG_DIR]:
        if _p not in sys.path:
            sys.path.insert(0, _p)

    from retriever import retrieve_context  # type: ignore

    sample_student: dict = {
        "Name": "Rahul",
        "Rank": 5000,
        "Preferred Branch": "Computer Science",
        "Budget": 200000,
        "Preferred Location": "South India",
    }

    profile_text = (
        f"Student wants {sample_student['Preferred Branch']} with rank "
        f"{sample_student['Rank']} and budget {sample_student['Budget']} "
        f"in {sample_student['Preferred Location']}"
    )

    print("[rag_pipeline] Retrieving college context...")
    context = retrieve_context(profile_text, top_k=5)
    print("[rag_pipeline] Context:\n", context)

    print("\n[rag_pipeline] Running RAG pipeline...\n")
    result = run_rag(sample_student, context)
    print("\n===== LLM Response =====\n")
    print(result)
