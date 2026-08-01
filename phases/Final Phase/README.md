# Final Phase — Telecom AI Agent Framework

This folder contains the integrated autonomous network-management POC.

## Components

| Component | Responsibility |
|---|---|
| `Orchestrator` | Agent registration, workflow state, sequencing, errors, events |
| `DiagnosticAgent` | Telemetry monitoring and anomaly detection |
| `PlanningAgent` | Approved remediation-plan generation |
| `ExecutionAgent` | Human-approved, allow-listed changes to the simulated network twin |
| `ValidationAgent` | Before/after checks and resolution decision |
| `MCPContextStore` | Shared context with headers, metadata, and payload |
| `ACPBroker` | Typed direct agent-to-agent messaging |
| `MemoryStore` | Bounded working context plus persistent operator feedback preferences |
| `IncidentKnowledgeStore` | Similar resolved incidents and validated RCA learning |
| `get_manuals` | RAG retrieval from FAISS using cosine similarity and OpenAI `text-embedding-3-small` |
| Dashboard UI | FastAPI-served HTML/CSS/JavaScript customer POC |

## Autonomous workflow

1. Diagnostic Agent reads current telemetry and detects an anomaly.
2. The Orchestrator stores telemetry and anomaly details in MCP.
3. Diagnostic Agent sends `ANOMALY_DETECTED` to Planning Agent through ACP.
   It first retrieves similar resolved incidents and attaches the likely RCA and evidence.
4. Planning Agent creates an allow-listed remediation plan and sends an approval request.
5. The workflow stops in `PENDING_APPROVAL` until a human approves or rejects it.
6. Execution Agent independently verifies the matching approval before changing the network twin.
7. Validation Agent compares before/after telemetry.
   A verified resolution is added to the incident RCA knowledge base for future diagnostics.
8. The workflow ends in `VALIDATED`, `REJECTED`, or `FAILED`; every decision is recorded.

## Planning, memory, and adaptation

The Orchestrator decomposes an investigation into detect, retrieve, plan, approve, execute, and validate steps. The assistant API remembers the most recently discussed service, so a follow-up such as “What about it?” remains grounded in the same service.

- Short-term context: memory-only, 12 turns maximum, 30-minute inactivity expiry.
- Conversation reset: clears short-term turns but retains explicit operator preferences.
- Full reset: clears both the conversation and retained feedback preference.
- Long-term feedback: stored in `data/operator_memory.json`, capped at 100 records per session.
- Adaptation: requests for concise or detailed explanations affect future Planning Agent rationales. Plan actions, rollback, tool allow-lists, and human approval never adapt.

The dashboard's **Memory & Feedback** page demonstrates the same question before and after feedback and displays why the response style changed.

API routes: `POST /assistant/message`, `GET /memory/{session_id}`, `DELETE /memory/{session_id}?scope=short|all`, and `POST /feedback`.

## Supported anomaly catalogue

The Final Phase includes packet loss, CPU saturation, high latency, low availability, high jitter, link flapping, DNS failures, authentication failures, call drops, RAN signal degradation, interface errors, queue congestion, low battery, and BGP instability. Rules and thresholds live in one compact `RULES` table, while generic safe normalization avoids duplicated agent code.

## Run

```powershell
..\..\.venv\Scripts\python.exe -m pip install -e .
..\..\.venv\Scripts\python.exe -m pytest -q
..\..\.venv\Scripts\python.exe -m uvicorn telecom_agent.api.app:app --port 8000
..\..\.venv\Scripts\python.exe -m uvicorn telecom_agent.api.acp_app:app --port 8002
```

Opening http://localhost:8000 serves the dashboard UI. Its CSS, JavaScript, and SVG image assets are under `frontend/static`.

Environment configuration uses only `OPENAI_API_KEY` for OpenAI manual embeddings through the official endpoint. The deterministic autonomous workflow remains available when provider-backed retrieval is unavailable.

Build the manuals index before enabling grounded planning:

```powershell
..\..\.venv\Scripts\python.exe scripts\ingest_manuals.py
```

`get_manuals` fails gracefully when the index or embedding provider is unavailable; the Planning Agent then uses only its approved deterministic plan templates.
