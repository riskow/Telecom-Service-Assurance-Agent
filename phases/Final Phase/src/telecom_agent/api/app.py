"""Cloud-ready REST interface for autonomous network workflows."""
from pathlib import Path
import re
from fastapi import FastAPI, HTTPException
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


class ApprovalDecision(BaseModel):
    approver: str = Field(min_length=1)
    comment: str = ""


class ConversationRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=80)
    message: str = Field(min_length=1, max_length=500)


class FeedbackRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=80)
    workflow_id: str = Field(min_length=1)
    rating: int = Field(ge=1, le=5)
    comment: str = Field(default="", max_length=500)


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


@app.get("/approvals")
def approvals():
    return [item.approval for item in workflow_history if item.approval and item.approval.status.value == "PENDING"]


@app.post("/workflows/resolve")
def resolve(request: ResolveRequest):
    result = orchestrator.resolve(request.service_id)
    workflow_history.insert(0, result)
    del workflow_history[100:]
    return result


@app.post("/assistant/message")
def assistant_message(request: ConversationRequest):
    match = re.search(r"\b[A-Z][A-Z0-9]*(?:-[A-Z0-9]+){1,}\b", request.message.upper())
    remembered = False
    service_id = match.group(0) if match else orchestrator.memory.last_service_id(request.session_id)
    if not service_id:
        orchestrator.memory.add_turn(request.session_id, "user", request.message)
        answer = "Please provide a service ID so I can detect anomalies and prepare a remediation plan."
        orchestrator.memory.add_turn(request.session_id, "assistant", answer)
        return {"answer": answer, "needs_service_id": True, "memory_used": False,
                "response_style": orchestrator.memory.preference(request.session_id)}
    remembered = match is None
    orchestrator.memory.add_turn(request.session_id, "user", request.message, service_id)
    result = orchestrator.resolve(service_id, request.session_id)
    workflow_history.insert(0, result)
    del workflow_history[100:]
    if result.state.value == "PENDING_APPROVAL":
        answer = f"A remediation plan for {service_id} is ready and awaiting human approval. {result.plan.rationale}"
    elif result.anomaly is None:
        answer = f"{service_id} is healthy; no remediation is required."
    else:
        answer = f"The workflow for {service_id} ended in {result.state.value}."
    orchestrator.memory.add_turn(request.session_id, "assistant", answer, service_id)
    return {"answer": answer, "needs_service_id": False, "memory_used": remembered,
            "resolved_service_id": service_id, "response_style": orchestrator.memory.preference(request.session_id),
            "workflow": result}


@app.get("/memory/{session_id}")
def memory_snapshot(session_id: str):
    return orchestrator.memory.snapshot(session_id)


@app.delete("/memory/{session_id}")
def reset_memory(session_id: str, scope: str = "short"):
    if scope not in {"short", "all"}:
        raise HTTPException(status_code=400, detail="scope must be short or all")
    orchestrator.memory.reset(session_id, scope)
    return {"reset": True, "scope": scope, "session_id": session_id}


@app.post("/feedback")
def store_feedback(request: FeedbackRequest):
    if not any(item.workflow_id == request.workflow_id for item in workflow_history):
        raise HTTPException(status_code=404, detail="Workflow not found")
    adaptation = orchestrator.memory.store_feedback(
        request.session_id, request.workflow_id, request.rating, request.comment)
    return {"stored": True, **adaptation}


@app.post("/workflows/{workflow_id}/approve")
def approve_workflow(workflow_id: str, decision: ApprovalDecision):
    try:
        return orchestrator.approve(workflow_id, decision.approver, decision.comment)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.post("/workflows/{workflow_id}/reject")
def reject_workflow(workflow_id: str, decision: ApprovalDecision):
    try:
        return orchestrator.reject(workflow_id, decision.approver, decision.comment)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.post("/network/reset")
def reset() -> dict[str, bool]:
    orchestrator.network.reset()
    orchestrator._pending.clear()
    workflow_history.clear()
    return {"reset": True}
