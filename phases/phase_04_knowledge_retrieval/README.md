# Phase 4 — Runbook knowledge retrieval

Runbooks are chunked, embedded with OpenAI `text-embedding-3-small`, L2-normalized, and stored in `faiss.IndexFlatIP`. Inner product over normalized vectors provides cosine similarity. `ingest.py` adds the telecom manuals from `dummy_telecom_data.txt`; `get_manuals` in `retriever.py` returns semantically relevant evidence to the Planning Agent.

Retrieval improves plan grounding. When no passage meets the relevance threshold, the agent reports missing knowledge and uses only an approved deterministic plan template. TF-IDF and dummy embeddings are not used. OpenAI authentication is read only from `OPENAI_API_KEY`; the official endpoint is used.
