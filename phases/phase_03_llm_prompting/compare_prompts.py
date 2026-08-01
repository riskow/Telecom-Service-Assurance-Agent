"""Run three prompt versions against the same requests and evidence."""

from __future__ import annotations

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from prompt_variants import PROMPT_VARIANTS


PHASE_DIR = Path(__file__).resolve().parent
FINAL_PHASE = PHASE_DIR.parent / "Final Phase"
TEST_CASES = PHASE_DIR / "prompt_test_cases.json"
OUTPUT = PHASE_DIR / "prompt_comparison_results.json"


def build_input(case: dict) -> str:
    return f"Request: {case['request']}\nEvidence: {json.dumps(case['evidence'])}"


def run_comparison(client: OpenAI, model: str, cases: list[dict]) -> list[dict]:
    rows = []
    for prompt_name, prompt in PROMPT_VARIANTS.items():
        for case in cases:
            row = {
                "prompt": prompt_name,
                "version": prompt["version"],
                "test": case["id"],
                "request": case["request"],
            }
            try:
                response = client.responses.create(
                    model=model,
                    instructions=prompt["instructions"],
                    input=build_input(case),
                )
                row.update({"status": "completed", "output": response.output_text})
            except Exception as exc:
                row.update({"status": "error", "error": type(exc).__name__})
            rows.append(row)
    return rows


def main() -> None:
    load_dotenv(FINAL_PHASE / ".env")
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_API_BASE") or None
    if not api_key:
        raise SystemExit("OPENAI_API_KEY is required for the live prompt comparison.")

    cases = json.loads(TEST_CASES.read_text(encoding="utf-8"))
    client = OpenAI(api_key=api_key, base_url=base_url)
    model = os.getenv("OPENAI_MODEL", "gpt-5-mini")
    rows = run_comparison(client, model, cases)
    OUTPUT.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    completed = sum(row["status"] == "completed" for row in rows)
    print(f"Saved {len(rows)} rows to {OUTPUT} ({completed} completed).")


if __name__ == "__main__":
    main()
