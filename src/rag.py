import json
import re
import numpy as np
from sentence_transformers import SentenceTransformer

_MODEL = None


def get_embedder():
    global _MODEL
    if _MODEL is None:
        _MODEL = SentenceTransformer("all-MiniLM-L6-v2")
    return _MODEL


def chunk_by_section(path: str = "data/raw/policies.md") -> list[dict]:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    parts = re.split(r"(?=^## P\d+)", text, flags=re.MULTILINE)
    chunks = []
    for p in parts:
        p = p.strip()
        m = re.match(r"^## (P\d+)", p)
        if m:
            chunks.append({"id": m.group(1), "text": p})
    return chunks


def chunk_fixed_size(path: str = "data/raw/policies.md", size: int = 200) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    return [{"id": f"F{i:02d}", "text": text[i:i + size]} for i in range(0, len(text), size)]


def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / denom) if denom > 0 else 0.0


def build_and_save_store():
    chunks = chunk_by_section()
    embs = get_embedder().encode([c["text"] for c in chunks])
    assert embs.shape[1] == 384
    np.save("data/processed/policy_embeddings.npy", embs)
    with open("data/processed/policy_chunks.json", "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2)
    print("Saved", len(chunks), "policy chunks.")


def retrieve(query: str, k: int = 3) -> list[dict]:
    with open("data/processed/policy_chunks.json", encoding="utf-8") as f:
        chunks = json.load(f)
    embs = np.load("data/processed/policy_embeddings.npy")
    q_emb = get_embedder().encode([query])[0]
    scored = []
    for c, e in zip(chunks, embs):
        scored.append({"id": c["id"], "text": c["text"], "score": cosine_sim(q_emb, e)})
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:k]


if __name__ == "__main__":
    build_and_save_store()