"""Query the Phase 4 FAISS database."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from faiss_store import retrieve


PHASE_DIR = Path(__file__).resolve().parent
DB_DIR = PHASE_DIR / "faiss_db"


def get_manuals(query: str, top_k: int = 3, min_score: float = 0.1) -> list[dict]:
    return retrieve(
        query,
        DB_DIR / "telecom.faiss",
        DB_DIR / "metadata.json",
        top_k=top_k,
        min_score=min_score,
    )


search = get_manuals


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default="transport packet loss latency alarm")
    parser.add_argument("--top-k", type=int, default=3)
    args = parser.parse_args()
    print(json.dumps(get_manuals(args.query, args.top_k), indent=2))


if __name__ == "__main__":
    main()
