import re
from src.rag import retrieve

MIN_SCORE = 0.30  # Adjust after evaluating all 12 in-scope + 3 out-of-scope queries


def build_prompt(query: str, chunks: list[dict], history: str = "") -> str:
    ctx_lines = [f"[{c['id']}] {c['text']}" for c in chunks] if chunks else ["INSUFFICIENT CONTEXT"]
    ctx = "\n".join(ctx_lines)
    return f"""Goal: Answer the customer care question accurately using only the provided context.
Context:
{ctx}
Conversation History:
{history}
Constraint: Answer only from the context, cite the source tag in square brackets, say "No policy found for this question." if context is insufficient, and keep the answer under 80 words.
Format: Plain text answer ending with [SOURCE_TAG].
Example:
Q: When is a refund instant?
A: Wallet refunds are instant once approved. [P02]
Q: What is the capital of Australia?
A: No policy found for this question.

Question: {query}
"""


def mock_llm(prompt: str) -> str:
    if "INSUFFICIENT CONTEXT" in prompt:
        return "No policy found for this question."
    m = re.search(r"Context:\n\[([^\]]+)\]\s*(.+)", prompt)
    if not m:
        return "No policy found for this question."
    tag, text = m.group(1), m.group(2).strip().split("\n")[0]
    return f"{text} [{tag}]"


def answer(query: str) -> str:
    hits = retrieve(query, k=3)
    if not hits or hits[0]["score"] < MIN_SCORE:
        return mock_llm(build_prompt(query, []))
    return mock_llm(build_prompt(query, hits))