"""Compare the Phase 2 template response with Phase 4 FAISS retrieval."""

from __future__ import annotations

import json
from typing import Callable

from types import SimpleNamespace
from retriever import search


def baseline_answer(query: str):
    return SimpleNamespace(summary="A fixed threshold detected a possible anomaly, but has no runbook context.",
                           confidence=0.2, uncertainty=["No retrieved operational knowledge."])


Search = Callable[..., list[dict]]
QUERIES = (
    "Analyse packet loss and latency for ENT-5G-001 on the transport path.",
    "Check the satellite invoice tax dispute for ENT-5G-001.",
)


def compare_query(query: str, search_fn: Search = search) -> dict:
    """Return a compact before/after record for one NOC question."""
    baseline = baseline_answer(query)
    passages = search_fn(query, top_k=3)
    return {
        "query": query,
        "without_retrieval": {
            "summary": baseline.summary,
            "confidence": baseline.confidence,
            "uncertainty": baseline.uncertainty,
        },
        "with_retrieval": {
            "status": "relevant_knowledge_found" if passages else "no_relevant_knowledge",
            "passages": passages,
        },
    }


def main() -> None:
    results = [compare_query(query) for query in QUERIES]
    print(
        json.dumps(
            {
                "embedding_model": "text-embedding-3-small",
                "similarity": "cosine",
                "vector_store": "faiss.IndexFlatIP",
                "results": results,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
