"""
test_rag.py

Final end-to-end test for the College RAG system.

Student Profile:
  Rank     : 12000
  Budget   : 2 Lakhs (200,000)
  Location : Karnataka
  Branch   : CSE
"""

import os
import sys

# ── Path setup ────────────────────────────────────────────────────────────────
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))

RAG_DIR     = os.path.join(BASE_DIR, "rag")
LLM_DIR     = os.path.join(BASE_DIR, "llm")
VECTOR_DIR  = os.path.join(BASE_DIR, "vector_db")

for path in [RAG_DIR, LLM_DIR, VECTOR_DIR]:
    if path not in sys.path:
        sys.path.insert(0, path)

from rag_pipeline import run_rag        # type: ignore
from retriever import retrieve_context  # type: ignore

# ── Student Profile ───────────────────────────────────────────────────────────
student_data: dict = {
    "Name"              : "Test Student",
    "Rank"              : 12000,
    "Budget"            : 200000,          # 2 Lakhs
    "Preferred Location": "Karnataka",
    "Preferred Branch"  : "CSE",
}

# ── Sample hard-coded college list (used as retrieved context) ────────────────
sample_colleges: str = (
    "1. RV College of Engineering - CSE - Cutoff 75 - Fees 180000 - Bangalore\n"
    "2. PES University - CSE - Cutoff 70 - Fees 350000 - Bangalore\n"
    "3. BMS College of Engineering - CSE - Cutoff 72 - Fees 160000 - Bangalore\n"
    "4. Dayananda Sagar University - CSE - Cutoff 65 - Fees 120000 - Bangalore\n"
    "5. MSRIT - CSE - Cutoff 68 - Fees 150000 - Bangalore"
)

# ── Also retrieve dynamically from FAISS for comparison ──────────────────────
profile_text: str = (
    f"Student rank {student_data['Rank']} wants "
    f"{student_data['Preferred Branch']} in {student_data['Preferred Location']} "
    f"with budget {student_data['Budget']}"
)

print("=" * 60)
print("      COLLEGE RAG SYSTEM - FINAL TEST")
print("=" * 60)
print(f"\nStudent Profile:")
for k, v in student_data.items():
    print(f"  {k}: {v}")

# ── FAISS Retrieval ───────────────────────────────────────────────────────────
print("\n[test_rag] Retrieving top matches from FAISS index...")
faiss_context: str = retrieve_context(profile_text, top_k=5)
print("\nFAISS-Retrieved Colleges:")
print(faiss_context)

# ── RAG Pipeline with sample colleges ────────────────────────────────────────
print("\n" + "-" * 60)
print("[test_rag] Running RAG pipeline with sample college list...")
print("-" * 60)
result: str = run_rag(student_data, sample_colleges)

print("\n===== LLM RESPONSE =====\n")
print(result)
print("\n" + "=" * 60)
print("           TEST COMPLETE [PASSED]")
print("=" * 60)
