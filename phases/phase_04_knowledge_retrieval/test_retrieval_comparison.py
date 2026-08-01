"""Focused tests for the before/after Phase 4 demonstration."""

from compare_retrieval import compare_query


def test_comparison_shows_source_backed_retrieval() -> None:
    def fake_search(query: str, top_k: int = 3) -> list[dict]:
        assert "ENT-5G-001" in query
        assert top_k == 3
        return [
            {
                "source": "knowledge_base/5g_degradation_runbook.md",
                "chunk_id": 1,
                "score": 0.82,
                "text": "Packet loss above 2% and latency above 60 ms indicate transport degradation.",
                "embedding_model": "text-embedding-3-small",
                "similarity": "cosine",
                "vector_store": "faiss.IndexFlatIP",
            }
        ]

    result = compare_query("Analyse transport alarms for ENT-5G-001", fake_search)

    assert result["without_retrieval"]["confidence"] == 0.2
    assert result["with_retrieval"]["status"] == "relevant_knowledge_found"
    assert result["with_retrieval"]["passages"][0]["source"].endswith("runbook.md")


def test_comparison_reports_missing_knowledge() -> None:
    result = compare_query("Check satellite billing for ENT-5G-001", lambda *args, **kwargs: [])

    assert result["with_retrieval"] == {
        "status": "no_relevant_knowledge",
        "passages": [],
    }
