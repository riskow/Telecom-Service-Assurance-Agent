"""Manual ingestion and RAG retrieval using OpenAI embeddings and FAISS cosine similarity."""
from __future__ import annotations
import json, os, re
from pathlib import Path
from collections.abc import Callable
import faiss
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv

MODEL = "text-embedding-3-small"
ROOT = Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT / "data" / "manuals.faiss"
METADATA_PATH = ROOT / "data" / "manuals_metadata.json"
MANUALS_PATH = ROOT / "data" / "dummy_knowledge.txt"
load_dotenv(ROOT / ".env")
Embedder = Callable[[list[str]], np.ndarray]


def _embed(texts: list[str]) -> np.ndarray:
    key=os.getenv("OPENAI_API_KEY")
    if not key: raise RuntimeError("OPENAI_API_KEY is required for get_manuals.")
    client=OpenAI(api_key=key)
    response=client.embeddings.create(model=MODEL,input=texts)
    vectors=np.asarray([item.embedding for item in response.data],dtype="float32")
    faiss.normalize_L2(vectors); return vectors


def _manuals(path: Path=MANUALS_PATH)->list[dict]:
    records=[]
    for block in re.split(r"\n\s*---\s*\n",path.read_text(encoding="utf-8")):
        if not block.strip(): continue
        identifier=""; title=""; body=[]
        for line in block.splitlines():
            if line.startswith("ID:"): identifier=line.split(":",1)[1].strip()
            elif line.startswith("Title:"): title=line.split(":",1)[1].strip()
            else: body.append(line.strip())
        records.append({"id":identifier,"title":title,"text":" ".join(x for x in body if x),"source":path.name})
    return records


def ingest_manuals(embedder: Embedder=_embed)->dict:
    manuals=_manuals(); vectors=embedder([f"{x['title']} {x['text']}" for x in manuals]); faiss.normalize_L2(vectors)
    index=faiss.IndexFlatIP(vectors.shape[1]); index.add(vectors); faiss.write_index(index,str(INDEX_PATH))
    metadata={"embedding_model":MODEL,"similarity":"cosine","dimension":vectors.shape[1],"manuals":manuals}
    METADATA_PATH.write_text(json.dumps(metadata,indent=2),encoding="utf-8"); return metadata


def get_manuals(query: str,top_k:int=3,min_score:float=0.2,embedder: Embedder=_embed)->list[dict]:
    """Return manuals ranked by cosine similarity."""
    try:
        if not INDEX_PATH.exists() or not METADATA_PATH.exists(): raise FileNotFoundError
        index=faiss.read_index(str(INDEX_PATH)); metadata=json.loads(METADATA_PATH.read_text(encoding="utf-8"))
        vector=embedder([query]); faiss.normalize_L2(vector)
        if vector.shape[1]!=index.d: raise ValueError("Manual index dimension mismatch; rebuild the index.")
        scores,positions=index.search(vector,min(top_k,index.ntotal)); output=[]
        for score,position in zip(scores[0],positions[0]):
            if position>=0 and float(score)>=min_score:
                output.append({**metadata["manuals"][int(position)],"score":float(score),"similarity":"cosine",
                               "embedding_model":metadata["embedding_model"]})
        return output
    except Exception:
        query_terms=set(re.findall(r"[a-z0-9]+",query.lower())); ranked=[]
        for manual in _manuals():
            terms=set(re.findall(r"[a-z0-9]+",f"{manual['title']} {manual['text']}".lower()))
            score=len(query_terms & terms)/max(1,len(query_terms))
            if score: ranked.append((score,manual))
        return [{**manual,"score":round(score,3),"similarity":"keyword-fallback",
                 "embedding_model":MODEL} for score,manual in sorted(ranked,key=lambda x:x[0],reverse=True)[:top_k]]
