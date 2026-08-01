from pathlib import Path
import numpy as np
from faiss_store import EMBEDDING_MODEL, build_database, read_entries, retrieve

SOURCE=Path(__file__).resolve().parent/"dummy_telecom_data.txt"


def fake_embeddings(texts):
    vectors=[]
    for text in texts:
        lowered=text.lower()
        vectors.append([1,0,0] if "packet" in lowered else [0.8,0.2,0] if "transport" in lowered else
                       [0,1,0] if "cpu" in lowered else [0,0,1])
    return np.asarray(vectors,dtype="float32")


def test_six_manuals_are_ingested_with_openai_model_metadata(tmp_path):
    metadata=build_database(SOURCE,tmp_path/"telecom.faiss",tmp_path/"metadata.json",fake_embeddings)
    assert metadata["entry_count"]==6 and len(read_entries(SOURCE))==6
    assert metadata["embedding_model"]==EMBEDDING_MODEL and metadata["similarity"]=="cosine"


def test_get_manuals_returns_cosine_ranked_transport_manual(tmp_path):
    index_path=tmp_path/"telecom.faiss"; metadata_path=tmp_path/"metadata.json"
    build_database(SOURCE,index_path,metadata_path,fake_embeddings)
    results=retrieve("packet loss latency",index_path,metadata_path,embedder=fake_embeddings)
    assert results[0]["id"]=="TEL-001" and results[0]["similarity"]=="cosine"
