"""Cloud-ready REST interface for autonomous network workflows."""
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from telecom_agent.orchestrator import Orchestrator

app = FastAPI(title="Telecom AI Agent Framework", version="2.0.0")
orchestrator = Orchestrator()
workflow_history = []
FRONTEND = Path(__file__).resolve().parents[3] / "frontend"
app.mount("/static", StaticFiles(directory=FRONTEND / "static"), name="static")


class ResolveRequest(BaseModel):
    service_id: str = Field(min_length=3)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "agents": 4, "network_mode": "simulated"}


@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(FRONTEND / "templates" / "index.html")


@app.get("/telemetry")
def telemetry():
    return orchestrator.network.services()


@app.get("/agents")
def agents():
    return [
        {"id": "diagnostic-agent", "name": "Diagnostic Agent", "status": orchestrator.diagnostic.state.value,
         "responsibility": "Monitor telemetry and detect anomalies"},
        {"id": "planning-agent", "name": "Planning Agent", "status": orchestrator.planning.state.value,
         "responsibility": "Use manuals and generate remediation plans"},
        {"id": "execution-agent", "name": "Execution Agent", "status": orchestrator.execution.state.value,
         "responsibility": "Apply allow-listed changes to the network twin"},
        {"id": "validation-agent", "name": "Validation Agent", "status": orchestrator.validation.state.value,
         "responsibility": "Verify post-change service recovery"},
    ]


@app.get("/workflows")
def workflows():
    return workflow_history


@app.post("/workflows/resolve")
def resolve(request: ResolveRequest):
    result = orchestrator.resolve(request.service_id)
    workflow_history.insert(0, result)
    del workflow_history[100:]
    return result


@app.post("/network/reset")
def reset() -> dict[str, bool]:
    orchestrator.network.reset()
    workflow_history.clear()
    return {"reset": True}
