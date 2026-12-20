# Policy RAG Report (Part D)

## Index Build
- **Embedding model:** `all-MiniLM-L6-v2`
- **Chunks indexed:** `12` (`data/processed/policy_chunks.json`)
- **Embeddings file:** `data/processed/policy_embeddings.npy`

## Retrieval & Grounding Notes
- Section-based chunking (`## Pxx`) preserves policy boundaries for citation tags.
- Queries below `MIN_SCORE` in `src/llm.py` refuse with `"No policy found for this question."`
