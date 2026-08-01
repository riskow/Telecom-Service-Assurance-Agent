# [Telecom-Service-Assurance-Agent]

A cloud-native POC for cooperating agents that detect, diagnose, and plan telecom remediation, with mandatory human approval before execution and validation.

## Autonomous network operation

![Human-gated autonomous network operation](final_deliverables/assets/current_workflow.png)

![Multi-agent telecom assurance architecture](final_deliverables/assets/engineering_architecture.png)

## Problem

Traditional operations require an engineer to monitor, diagnose, plan, change, and verify the network. This framework coordinates four specialized agents to perform the full loop automatically, reducing restoration time and repetitive operational effort.

## Agent workflow

```text
Telemetry -> Diagnostic Agent -> MCP context -> ACP notification
          -> Planning Agent -> Human Approval -> Execution Agent -> Validation Agent
          -> resolved state or bounded failure
```

- **Diagnostic Agent** monitors telemetry and detects threshold violations.
- **Planning Agent** selects an approved remediation plan.
- **Execution Agent** applies allow-listed changes to an isolated network twin only after verifying an approved human authorization record.
- **Validation Agent** compares before/after telemetry and confirms recovery.
- **Orchestrator** registers agents, sequences tasks, records events, and handles failures.
- **MCP** stores shared headers, metadata, telemetry, plans, and results.
- **ACP** carries typed direct messages between agents.
- **`get_manuals` RAG tool** retrieves manuals with OpenAI `text-embedding-3-small` and cosine similarity over a FAISS index.

The POC never connects to production network elements. Autonomous changes are real state transitions inside `SimulatedNetwork` and can be safely demonstrated and tested.

## Run locally

```powershell
cd "phases\Final Phase"
..\..\.venv\Scripts\python.exe -m pip install -e .
..\..\.venv\Scripts\python.exe -m uvicorn telecom_agent.api.app:app --host 127.0.0.1 --port 8000
```

Or run all services with `docker compose up --build`.

- MCP, orchestration API, and dashboard: http://localhost:8000
- ACP broker: ws://localhost:8002/acp

The nine phase folders document and demonstrate the incremental build. The integrated framework is in [`phases/Final Phase`](<phases/Final Phase/README.md>).
