"""Build the Final Phase manual index with OpenAI text-embedding-3-small."""
from telecom_agent.knowledge import INDEX_PATH, ingest_manuals

if __name__ == "__main__":
    metadata=ingest_manuals()
    print(f"Ingested {len(metadata['manuals'])} manuals into {INDEX_PATH}")
