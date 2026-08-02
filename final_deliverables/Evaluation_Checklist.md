# Evaluation Checklist Validation

Status: **Meets the minimum evidence bar.** The official OpenAI API key was verified, both FAISS indexes were rebuilt, and the live comparison completed all nine prompt/test combinations.

| Required evidence | Status | Repository evidence |
|---|---|---|
| Problem framing document | Pass | `02_Problem_Framing_Document.docx` — two pages covering persona, workflow, success and failures |
| Forced demo script | Pass | `03_Demo_Script.py` and `03_Demo_Output.json` — five forced interactions |
| Retrieval proof | Pass | `phases/Final Phase/tests/test_manual_retrieval.py` and `phases/phase_04_knowledge_retrieval` |
| Tool usage proof | Pass | `phases/phase_05_tool_usage` plus guarded execution tests |
| Memory proof | Pass | `phases/Final Phase/tests/test_memory_adaptation.py` — context carry-over and scoped reset |
| Adaptation proof | Pass | Same test file — persisted feedback and before/after response styles |
| Evaluation report with root cause and fix | Pass | `04_Evaluation_Report_UPDATED.docx` (latest regenerated copy; the original is currently open in Word) |
| Safety enforcement | Pass | `test_execution_safety.py` — missing approval and non-allow-listed actions are blocked |
| Framework usage/justification | Pass | FastAPI, FAISS, OpenAI SDK, MCP/ACP plus rationale in `05_Engineering_and_Product_Justification.docx` |
| Prompt comparison rule | Pass (live evidence) | Three prompts × same three cases = nine live rows in `evaluation/prompt_comparison.md`, with complete outputs in `evaluation/live_prompt_comparison_results.json` |

## Prompt comparison disclosure

The default runner calls the official OpenAI endpoint using only `OPENAI_API_KEY`. The latest live run completed 9/9 rows. An optional `--offline` mode remains available for deterministic tests, and writes separate files so it cannot overwrite the live evidence.

Run live:

```powershell
.\.venv\Scripts\python.exe phases\phase_03_llm_prompting\compare_prompts.py
```

Optional controlled offline evidence:

```powershell
.\.venv\Scripts\python.exe phases\phase_03_llm_prompting\compare_prompts.py --offline
```
