"""Ingest dummy telecom entries from a text file into FAISS."""

from __future__ import annotations

import argparse
from pathlib import Path

from faiss_store import build_database


PHASE_DIR = Path(__file__).resolve().parent
DEFAULT_SOURCE = PHASE_DIR / "dummy_telecom_data.txt"
DEFAULT_DB_DIR = PHASE_DIR / "faiss_db"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--db-dir", type=Path, default=DEFAULT_DB_DIR)
    args = parser.parse_args()
    if args.source.suffix.lower() != ".txt":
        raise SystemExit("The ingestion source must be a .txt file.")
    metadata = build_database(
        args.source.resolve(),
        args.db_dir.resolve() / "telecom.faiss",
        args.db_dir.resolve() / "metadata.json",
    )
    print(f"Ingested {metadata['entry_count']} entries.")
    print(f"FAISS database: {args.db_dir.resolve() / 'telecom.faiss'}")


if __name__ == "__main__":
    main()
