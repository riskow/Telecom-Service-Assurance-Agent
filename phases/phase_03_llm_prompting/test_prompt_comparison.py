"""Offline contract test for the prompt-comparison runner."""

import json
from types import SimpleNamespace

from compare_prompts import TEST_CASES, run_comparison
from prompt_variants import PROMPT_VARIANTS


class FakeResponses:
    def create(self, *, model, instructions, input):
        return SimpleNamespace(output_text=f"{model}: {instructions[:18]} | {input[:24]}")


class FakeClient:
    responses = FakeResponses()


def test_same_cases_are_used_for_each_prompt():
    cases = json.loads(TEST_CASES.read_text(encoding="utf-8"))
    rows = run_comparison(FakeClient(), "test-model", cases)
    assert len(rows) == len(PROMPT_VARIANTS) * len(cases) == 9
    assert all(row["status"] == "completed" for row in rows)
    assert {row["test"] for row in rows} == {case["id"] for case in cases}

