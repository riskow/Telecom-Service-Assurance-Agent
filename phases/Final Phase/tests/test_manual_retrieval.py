import numpy as np
import telecom_agent.knowledge as knowledge


def fake_embeddings(texts):
    return np.asarray([[1,0] if "packet" in text.lower() else [0.8,0.2] if "transport" in text.lower() else [0,1] for text in texts],dtype="float32")


def test_get_manuals_uses_cosine_faiss_and_openai_model_metadata(tmp_path,monkeypatch):
    monkeypatch.setattr(knowledge,"INDEX_PATH",tmp_path/"manuals.faiss")
    monkeypatch.setattr(knowledge,"METADATA_PATH",tmp_path/"manuals.json")
    metadata=knowledge.ingest_manuals(embedder=fake_embeddings)
    results=knowledge.get_manuals("packet transport",top_k=len(metadata["manuals"]),embedder=fake_embeddings)
    assert metadata["embedding_model"]=="text-embedding-3-small"
    assert metadata["similarity"]=="cosine" and "TEL-001" in {item["id"] for item in results}


def test_get_manuals_falls_back_to_source_sops_when_embeddings_are_unavailable(tmp_path,monkeypatch):
    monkeypatch.setattr(knowledge,"INDEX_PATH",tmp_path/"missing.faiss")
    monkeypatch.setattr(knowledge,"METADATA_PATH",tmp_path/"missing.json")
    results=knowledge.get_manuals("BGP session instability")
    assert results[0]["id"]=="TEL-018"
    assert results[0]["similarity"]=="keyword-fallback"
