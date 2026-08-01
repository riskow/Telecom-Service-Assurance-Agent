# Final Deliverables

1. **Working AI Agent** - the complete application is the adjacent `Final Phase` folder; setup and run instructions are in `../Final Phase/README.md`.
2. **Problem Framing Document** - `02_Problem_Framing_Document.docx` (two pages).
3. **Demo Script** - `03_Demo_Script.py`; running it writes `03_Demo_Output.json` in this folder.
4. **Evaluation Report** - `04_Evaluation_Report.docx`; raw metrics are in `../Final Phase/evaluation/latest_results.json`.
5. **Engineering & Product Justification** - `05_Engineering_and_Product_Justification.docx`.

## Final verification

From the repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest "phases\Final Phase\tests" -q
.\.venv\Scripts\python.exe phases\final_deliverables\03_Demo_Script.py
.\.venv\Scripts\python.exe "phases\Final Phase\evaluation\run_evaluation.py" --offline-embeddings
```

Run the dashboard with:

```powershell
cd "phases\Final Phase"
..\..\.venv\Scripts\python.exe -m uvicorn telecom_agent.api.app:app --host 127.0.0.1 --port 8000
```

Demo login: `noc_engineer` / `noc123`.
