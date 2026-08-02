# Final Deliverables

1. **Working AI Agent** - the complete application is in `../phases/Final Phase`; setup and run instructions are in `../phases/Final Phase/README.md`.
2. **Problem Framing Document** - `02_Problem_Framing_Document.docx` (two pages).
3. **Demo Script** - `03_Demo_Script.py`; running it writes `03_Demo_Output.json` in this folder.
4. **Evaluation Report** - `04_Evaluation_Report.docx`; source tests are in `../phases/Final Phase/tests`.
5. **Engineering & Product Justification** - `05_Engineering_and_Product_Justification.docx`.
6. **Evaluation Checklist** - `Evaluation_Checklist.md`; prompt comparison evidence is under `../phases/phase_03_llm_prompting/prompt_comparison_table.md`.

## Final verification

From the repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest "phases\Final Phase\tests" -q
.\.venv\Scripts\python.exe final_deliverables\03_Demo_Script.py
.\.venv\Scripts\python.exe "evaluation\run_evaluation.py"
```

The command above loads `OPENAI_API_KEY` from `phases/Final Phase/.env`, verifies the official OpenAI embeddings endpoint, and records provider evidence in `evaluation/latest_results.json`. Use `--offline` only to test the labelled keyword-fallback path.

Run the dashboard with:

```powershell
cd "phases\Final Phase"
..\..\.venv\Scripts\python.exe -m uvicorn telecom_agent.api.app:app --host 127.0.0.1 --port 8000
```

Demo login: `noc_engineer` / `noc123`.
