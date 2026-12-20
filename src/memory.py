import re
import numpy as np
from src.rag import cosine_sim, get_embedder

MAX_CONTEXT_TOKENS = 150


class Memory:
    def __init__(self):
        self.buffer: list[dict] = []
        self.key_facts: dict = {}
        self.vectors: list[dict] = []
        self.turn_count = 0

    def add_turn(self, role: str, text: str):
        self.buffer.append({"role": role, "text": text})
        if role == "user":
            self.turn_count += 1
            m_name = re.search(r"(?:I am|My name is)\s+([A-Z][a-z]+)", text)
            if m_name:
                self.key_facts["name"] = m_name.group(1)
            m_city = re.search(r"from\s+([A-Z][a-z]+)", text)
            if m_city:
                self.key_facts["city"] = m_city.group(1)
            m_ord = re.search(r"ORD\d{6}", text.upper())
            if m_ord:
                self.key_facts["last_order_id"] = m_ord.group(0)
            emb = get_embedder().encode([text])[0]
            self.vectors.append({"turn": self.turn_count, "text": text, "emb": emb})

    def recall(self, query: str, k: int = 2) -> list[dict]:
        if not self.vectors:
            return []
        q_emb = get_embedder().encode([query])[0]
        scored = [
            {"turn": v["turn"], "text": v["text"], "score": cosine_sim(q_emb, v["emb"])}
            for v in self.vectors
        ]
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:k]

    def history_for_prompt(self) -> tuple[str, int, bool]:
        kept = []
        tokens = 0
        dropped = False
        for turn in reversed(self.buffer):
            t_len = len(turn["text"].split())
            if tokens + t_len <= MAX_CONTEXT_TOKENS:
                kept.append(f"{turn['role']}: {turn['text']}")
                tokens += t_len
            else:
                dropped = True
                break
        return "\n".join(reversed(kept)), tokens, dropped