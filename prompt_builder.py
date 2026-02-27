"""
llm/prompt_builder.py

Builds the LLM prompt from student profile data and retrieved college context.
"""


def get_prompt(student_data: dict, retrieved_colleges: str) -> str:
    """
    Generate a structured prompt for the LLM.

    Args:
        student_data (dict): Student profile info (rank, budget, preferred branch, etc.).
        retrieved_colleges (str): Formatted college context from the retriever.

    Returns:
        str: A ready-to-send prompt string.
    """
    student_summary = "\n".join(f"  {k}: {v}" for k, v in student_data.items())

    prompt = f"""You are a helpful college admission counselor.

Student Profile:
{student_summary}

Top Matching Colleges:
{retrieved_colleges}

Based on the student profile and the colleges listed above, recommend the best options
and explain why each is a good fit. Be concise and specific.
"""
    return prompt
