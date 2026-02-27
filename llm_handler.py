"""
llm/llm_handler.py

Handles sending a prompt to the LLM and returning the response.
Swap out the stub below with your actual LLM client (OpenAI, Gemini, Ollama, etc.)
"""


def generate_response(prompt: str) -> str:
    """
    Send a prompt to the LLM and return its response.

    Args:
        prompt (str): The full prompt string to send to the model.

    Returns:
        str: The LLM's text response.

    NOTE: Replace the stub below with your real LLM call, e.g.:
        import openai
        response = openai.chat.completions.create(...)
        return response.choices[0].message.content
    """
    # ── STUB – replace with real LLM integration ──────────────────────────────
    print("[llm_handler] (Stub) Prompt received. Returning mock response.")
    return (
        "[Mock LLM Response]\n"
        "Based on your profile, here are the recommended colleges from the retrieved list.\n"
        "Integrate a real LLM (OpenAI / Gemini / Ollama) to get actual recommendations."
    )
