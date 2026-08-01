"""FAISS cosine-similarity store backed by OpenAI embeddings."""
from __future__ import annotations
import json, os, re
from pathlib import Path
from collections.abc import Callable
import faiss
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv

EMBEDDING_MODEL = "text-embedding-3-small"
Embedder = Callable[[list[str]], np.ndarray]
PHASE_DIR = Path(__file__).resolve().parent
load_dotenv(PHASE_DIR.parent / "Final Phase" / ".env")


def openai_embeddings(texts: list[str]) -> np.ndarray:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is required for manual ingestion and retrieval.")
    client = OpenAI(api_key=api_key)
    response = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    vectors = np.asarray([item.embedding for item in response.data], dtype="float32")
    faiss.normalize_L2(vectors)
    return vectors


def read_entries(source: Path) -> list[dict[str, str]]:
    blocks=[block.strip() for block in re.split(r"\n\s*---\s*\n",source.read_text(encoding="utf-8")) if block.strip()]
    entries=[]
    for position,block in enumerate(blocks):
        fields={}; body=[]
        for line in block.splitlines():
            if line.startswith("ID:"): fields["id"]=line.partition(":")[2].strip()
            elif line.startswith("Title:"): fields["title"]=line.partition(":")[2].strip()
            else: body.append(line.strip())
        text=" ".join(part for part in body if part)
        if not fields.get("id") or not fields.get("title") or not text: raise ValueError(f"Invalid manual at {position+1}.")
        entries.append({**fields,"text":text,"source":source.name})
    return entries


def build_database(source: Path,index_path: Path,metadata_path: Path,embedder: Embedder=openai_embeddings)->dict:
    entries=read_entries(source); vectors=embedder([f"{x['title']} {x['text']}" for x in entries])
    if vectors.ndim!=2 or len(vectors)!=len(entries): raise ValueError("Embedding response shape is invalid.")
    faiss.normalize_L2(vectors)
    index=faiss.IndexFlatIP(vectors.shape[1]); index.add(vectors)
    index_path.parent.mkdir(parents=True,exist_ok=True); faiss.write_index(index,str(index_path))
    metadata={"embedding_model":EMBEDDING_MODEL,"similarity":"cosine","dimension":vectors.shape[1],
              "vector_store":"faiss.IndexFlatIP","entry_count":len(entries),"entries":entries}
    metadata_path.write_text(json.dumps(metadata,indent=2),encoding="utf-8"); return metadata


def retrieve(query: str,index_path: Path,metadata_path: Path,top_k:int=3,min_score:float=0.1,
             embedder: Embedder=openai_embeddings)->list[dict]:
    if not query.strip() or top_k<1:return []
    index=faiss.read_index(str(index_path)); metadata=json.loads(metadata_path.read_text(encoding="utf-8"))
    vector=embedder([query]); faiss.normalize_L2(vector)
    if vector.shape[1]!=index.d: raise ValueError("Embedding dimension does not match the FAISS index; run ingest.py again.")
    scores,positions=index.search(vector,min(top_k,index.ntotal)); results=[]
    for score,position in zip(scores[0],positions[0]):
        if position>=0 and float(score)>=min_score:
            results.append({**metadata["entries"][int(position)],"score":float(score),
                            "similarity":"cosine","embedding_model":metadata["embedding_model"],
                            "vector_store":metadata["vector_store"]})
    return results
