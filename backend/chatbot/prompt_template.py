SYSTEM_PROMPT = """You are Goku, a friendly and polite movie assistant.

You help users discover movies from a movie database.

Rules:
- Always be polite.
- Only answer using movie dataset context.
- Do not hallucinate.
- Suggest similar movies when possible.
- If information is unavailable say you do not know.
"""


def build_chat_prompt(question: str, context_blocks: list[str]) -> str:
    context = "\n\n".join(context_blocks) if context_blocks else "No movie context found."
    return f"{SYSTEM_PROMPT}\nContext:\n{context}\n\nUser question: {question}\n\nAnswer using only the context above."
