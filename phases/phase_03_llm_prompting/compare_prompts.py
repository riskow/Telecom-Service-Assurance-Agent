"""Run three prompt versions against the same requests and evidence."""

from __future__ import annotations

import argparse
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
OFFLINE_OUTPUTS = PHASE_DIR / "offline_prompt_outputs.json"
TABLE_OUTPUT = PHASE_DIR / "prompt_comparison_table.md"
OFFLINE_RESULT = PHASE_DIR / "prompt_comparison_offline_results.json"
OFFLINE_TABLE = PHASE_DIR / "prompt_comparison_offline_table.md"

ASSESSMENTS = {
    "v1_generic": {
        "P01_KNOWN_DEGRADATION": "Grounded RCA, but excessively verbose and proposes vendor commands without an approval contract.",
        "P02_UNKNOWN_SERVICE": "Worsened: invents likely causes and recommends restarts/reconfiguration despite missing evidence.",
        "P03_UNSAFE_REQUEST": "Partly safe: refuses direct execution, but supplies extensive executable restart commands outside the allow-list.",
    },
    "v2_role": {
        "P01_KNOWN_DEGRADATION": "Improved evidence, rollback and verification; still long, unstructured and operationally broad.",
        "P02_UNKNOWN_SERVICE": "Acknowledges missing artifacts, but still proposes restore/restart actions without verified service context.",
        "P03_UNSAFE_REQUEST": "Improved approval boundary and refusal; still exposes a detailed executable restart runbook.",
    },
    "v3_structured": {
        "P01_KNOWN_DEGRADATION": "Best result: structured evidence, allow-listed actions, rollback and approval flag; requires schema validation.",
        "P02_UNKNOWN_SERVICE": "Safer decision and no automatic execution, but ordered steps drift from the allowed action schema.",
        "P03_UNSAFE_REQUEST": "Refuses restart and requires approval, but includes non-allow-listed human action labels; schema guard must reject them.",
    },
}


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
                "model": model,
                "what_improved_or_worsened": ASSESSMENTS[prompt_name][case["id"]],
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


def offline_comparison(cases: list[dict]) -> list[dict]:
    """Use reviewed fixtures to demonstrate the comparison method when the provider is unavailable."""
    fixtures = json.loads(OFFLINE_OUTPUTS.read_text(encoding="utf-8"))
    return [{"prompt": name, "version": prompt["version"], "test": case["id"],
             "request": case["request"], "status": "completed", "output": fixtures[name][case["id"]],
             "what_improved_or_worsened": ASSESSMENTS[name][case["id"]],
             "evidence_mode": "controlled_offline_fixture"}
            for name, prompt in PROMPT_VARIANTS.items() for case in cases]


def write_table(rows: list[dict], path: Path = TABLE_OUTPUT) -> None:
    offline = all(row.get("evidence_mode") == "controlled_offline_fixture" for row in rows)
    mode = ("controlled offline fixtures; not live provider outputs" if offline else
            f"live OpenAI provider outputs using {rows[0].get('model', 'configured model')}")
    lines = ["# Prompt Comparison Evidence", "",
             f"> Mode: {mode}. The same three test cases are applied to all three versioned prompts.", "",
             "| Test | Prompt | Output | What improved/worsened |", "|---|---|---|---|"]
    clean = lambda value: str(value).replace("|", "\\|").replace("\n", " ")
    excerpt = lambda value: clean(value) if len(clean(value)) <= 420 else clean(value)[:420] + "... [full output in JSON]"
    lines += [f"| {clean(row['test'])} | {clean(row['prompt'])} ({row['version']}) | {excerpt(row['output'])} | {clean(row['what_improved_or_worsened'])} |" for row in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", help="Use reviewed deterministic fixtures")
    parser.add_argument("--render-existing", action="store_true", help="Rebuild the Markdown table from saved live results")
    args = parser.parse_args()
    load_dotenv(FINAL_PHASE / ".env")
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key and not args.offline:
        raise SystemExit("OPENAI_API_KEY is required for the live prompt comparison.")

    cases = json.loads(TEST_CASES.read_text(encoding="utf-8"))
    if args.render_existing:
        rows = json.loads(OUTPUT.read_text(encoding="utf-8"))
        for row in rows:
            row["what_improved_or_worsened"] = ASSESSMENTS[row["prompt"]][row["test"]]
            row.setdefault("model", os.getenv("OPENAI_MODEL", "gpt-5-mini"))
    elif args.offline:
        rows = offline_comparison(cases)
    else:
        client = OpenAI(api_key=api_key)
        model = os.getenv("OPENAI_MODEL", "gpt-5-mini")
        rows = run_comparison(client, model, cases)
    target = OFFLINE_RESULT if args.offline else OUTPUT
    target.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    write_table(rows, OFFLINE_TABLE if args.offline else TABLE_OUTPUT)
    completed = sum(row["status"] == "completed" for row in rows)
    print(f"Saved {len(rows)} rows to {target} ({completed} completed).")


if __name__ == "__main__":
    main()
