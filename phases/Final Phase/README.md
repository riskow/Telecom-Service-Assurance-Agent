# Final Phase — Telecom AI Agent Framework

This folder contains the integrated autonomous network-management POC.

## Components

| Component | Responsibility |
|---|---|
| `Orchestrator` | Agent registration, workflow state, sequencing, errors, events |
| `DiagnosticAgent` | Telemetry monitoring and anomaly detection |
| `PlanningAgent` | Approved remediation-plan generation |
| `ExecutionAgent` | Allow-listed changes to the simulated network twin |
| `ValidationAgent` | Before/after checks and resolution decision |
| `MCPContextStore` | Shared context with headers, metadata, and payload |
| `ACPBroker` | Typed direct agent-to-agent messaging |
| `get_manuals` | RAG retrieval from FAISS using cosine similarity and OpenAI `text-embedding-3-small` |
| Dashboard UI | FastAPI-served HTML/CSS/JavaScript customer POC |

## Autonomous workflow

1. Diagnostic Agent reads current telemetry and detects an anomaly.
2. The Orchestrator stores telemetry and anomaly details in MCP.
3. Diagnostic Agent sends `ANOMALY_DETECTED` to Planning Agent through ACP.
4. Planning Agent creates an allow-listed remediation plan.
5. Execution Agent changes the isolated network twin.
6. Validation Agent compares before/after telemetry.
7. The workflow ends in `VALIDATED` or `FAILED`; every action is recorded.

## Run

```powershell
..\..\.venv\Scripts\python.exe -m pip install -e .
..\..\.venv\Scripts\python.exe -m pytest -q
..\..\.venv\Scripts\python.exe -m uvicorn telecom_agent.api.app:app --port 8000
..\..\.venv\Scripts\python.exe -m uvicorn telecom_agent.api.acp_app:app --port 8002
```

Opening http://localhost:8000 serves the dashboard UI. Its CSS, JavaScript, and SVG image assets are under `frontend/static`.

Environment variables use `OPENAI_API_KEY` and `OPENAI_API_BASE` for OpenAI manual embeddings. The deterministic autonomous workflow remains available when provider-backed retrieval is unavailable.

Build the manuals index before enabling grounded planning:

```powershell
..\..\.venv\Scripts\python.exe scripts\ingest_manuals.py
```

`get_manuals` fails gracefully when the index or embedding provider is unavailable; the Planning Agent then uses only its approved deterministic plan templates.
