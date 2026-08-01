"""Human-gated detect-plan-approve-execute-validate orchestration."""
from __future__ import annotations
import time
import uuid

from telecom_agent.agents.diagnostics_agent import DiagnosticAgent
from telecom_agent.agents.execution_agent import ExecutionAgent
from telecom_agent.agents.planning_agent import PlanningAgent
from telecom_agent.agents.validation_agent import ValidationAgent
from telecom_agent.knowledge import get_manuals
from telecom_agent.memory import MemoryStore
from telecom_agent.incident_knowledge import IncidentKnowledgeStore
from telecom_agent.models import (
    ApprovalStatus, HumanApproval, WorkflowEvent, WorkflowResult, WorkflowState, utc_now,
)
from telecom_agent.network import SimulatedNetwork
from telecom_agent.protocols.acp import ACPBroker
from telecom_agent.protocols.mcp import MCPContextStore


class Orchestrator:
    """Coordinates agents and enforces human approval before execution."""
    def __init__(self, network: SimulatedNetwork | None = None,
                 memory: MemoryStore | None = None) -> None:
        self.network = network or SimulatedNetwork()
        self.mcp = MCPContextStore()
        self.acp = ACPBroker()
        self.incident_knowledge = IncidentKnowledgeStore()
        self.diagnostic = DiagnosticAgent(self.network, self.incident_knowledge)
        self.planning = PlanningAgent()
        self.execution = ExecutionAgent(self.network)
        self.validation = ValidationAgent(self.network, self.incident_knowledge)
        self.memory = memory or MemoryStore()
        self._pending: dict[str, dict] = {}
        self._register_agents()

    def _register_agents(self) -> None:
        self.acp.register("planning-agent", lambda message: self.planning.plan(
            message["payload"]["anomaly"], message["payload"].get("manuals", []),
            message["payload"].get("response_style", "standard")))
        self.acp.register("human-approval", lambda message: message["payload"]["approval"])
        self.acp.register("execution-agent", lambda message: self.execution.execute(
            message["payload"]["plan"], message["payload"].get("approval")))
        self.acp.register("validation-agent", lambda message: self.validation.validate(
            message["payload"]["anomaly"], message["payload"]["before"],
            message["payload"].get("workflow_id", ""), message["payload"].get("action", "")))

    def resolve(self, service_id: str, session_id: str = "default") -> WorkflowResult:
        """Detect and plan only; a changed service stops at PENDING_APPROVAL."""
        started = time.perf_counter()
        message_start = len(self.acp.messages)
        for agent in (self.diagnostic, self.planning, self.execution, self.validation):
            agent.start()
        workflow_id = str(uuid.uuid4())
        events: list[WorkflowEvent] = []
        response_style = self.memory.preference(session_id)
        self.mcp.create(workflow_id, {"workflow_id": workflow_id, "service_id": service_id,
                        "session_id": session_id, "response_style": response_style, "schema": "mcp/1.0"})

        def event(agent: str, action: str, status: str, detail: str) -> None:
            events.append(WorkflowEvent(agent=agent, action=action, status=status, detail=detail))

        try:
            event("orchestrator", "dispatch", "RUNNING", f"Assigned telemetry inspection for {service_id}")
            before, anomaly = self.diagnostic.inspect(service_id)
            self.mcp.put(workflow_id, "telemetry_before", before)
            self.mcp.put(workflow_id, "anomaly", anomaly)
            if anomaly is None:
                event("diagnostic-agent", "detect", "HEALTHY", "No threshold breach detected; no execution required")
                return self._finish(WorkflowResult(workflow_id=workflow_id, service_id=service_id,
                    state=WorkflowState.VALIDATED, events=events), started)

            event("diagnostic-agent", "detect", "COMPLETED",
                  f"{anomaly.anomaly_type}: {anomaly.metric}={anomaly.observed} breached {anomaly.threshold}")
            event("diagnostic-agent", "historical_rca", "COMPLETED",
                  f"RCA: {anomaly.likely_rca}; similar incidents: {len(anomaly.similar_incidents)}")
            try:
                manuals = get_manuals(f"{anomaly.anomaly_type} {anomaly.metric} remediation")
                event("rag-retrieval", "get_manuals", "COMPLETED", f"Retrieved {len(manuals)} manual(s) using cosine similarity")
            except Exception as exc:
                manuals = []
                event("rag-retrieval", "get_manuals", "FALLBACK", f"Manual retrieval unavailable: {type(exc).__name__}")
            self.mcp.put(workflow_id, "manuals", manuals)
            plan = self.acp.send("diagnostic-agent", "planning-agent", "ANOMALY_DETECTED",
                                 {"anomaly": anomaly, "manuals": manuals,
                                  "response_style": response_style})
            self.mcp.put(workflow_id, "plan", plan)
            event("planning-agent", "plan", "COMPLETED", plan.rationale)
            event("memory", "apply_preference", "COMPLETED",
                  f"Applied {response_style} response style for session {session_id}")

            approval = HumanApproval(workflow_id=workflow_id, service_id=service_id,
                                     plan_summary=(f"RCA: {anomaly.likely_rca}. Actions: " +
                                                   "; ".join(step.action for step in plan.steps)))
            self.acp.send("planning-agent", "human-approval", "APPROVAL_REQUESTED", {"approval": approval})
            self.mcp.put(workflow_id, "human_approval", approval)
            event("planning-agent", "request_approval", "PENDING", "Plan sent for mandatory human approval")
            result = WorkflowResult(workflow_id=workflow_id, service_id=service_id,
                state=WorkflowState.PENDING_APPROVAL, anomaly=anomaly, plan=plan, approval=approval,
                events=events, acp_messages=list(self.acp.messages[message_start:]))
            self._pending[workflow_id] = {"result": result, "before": before,
                                          "message_end": len(self.acp.messages), "started": started}
            return self._finish(result, started)
        except Exception as exc:
            event("orchestrator", "error", "FAILED", f"{type(exc).__name__}: {exc}")
            return self._finish(WorkflowResult(workflow_id=workflow_id, service_id=service_id,
                state=WorkflowState.FAILED, events=events,
                acp_messages=list(self.acp.messages[message_start:]), error=str(exc)), started)

    def approve(self, workflow_id: str, approver: str, comment: str = "") -> WorkflowResult:
        pending = self._pending.get(workflow_id)
        if not pending:
            raise KeyError(f"No pending approval for workflow {workflow_id}")
        result: WorkflowResult = pending["result"]
        approval = result.approval
        if approval is None or approval.status != ApprovalStatus.PENDING:
            raise ValueError("Approval has already been decided")
        approval.status, approval.approver, approval.comment, approval.decided_at = (
            ApprovalStatus.APPROVED, approver, comment, utc_now())
        self.mcp.put(workflow_id, "human_approval", approval)
        result.events.append(WorkflowEvent(agent="human-approver", action="approve", status="APPROVED",
                                           detail=f"Approved by {approver}"))
        try:
            execution = self.acp.send("human-approval", "execution-agent", "PLAN_APPROVED",
                                      {"plan": result.plan, "approval": approval})
            result.execution = execution
            self.mcp.put(workflow_id, "execution", execution)
            result.events.append(WorkflowEvent(agent="execution-agent", action="execute", status="COMPLETED",
                                               detail="; ".join(item.detail for item in execution)))
            validation = self.acp.send("execution-agent", "validation-agent", "CHANGE_APPLIED",
                                       {"anomaly": result.anomaly, "before": pending["before"],
                                        "workflow_id": workflow_id,
                                        "action": result.plan.steps[0].action})
            result.validation = validation
            self.mcp.put(workflow_id, "validation", validation)
            result.state = WorkflowState.VALIDATED if validation.resolved else WorkflowState.FAILED
            result.events.append(WorkflowEvent(agent="validation-agent", action="validate",
                status="COMPLETED" if validation.resolved else "FAILED", detail="; ".join(validation.checks)))
            result.events.append(WorkflowEvent(agent="orchestrator", action="complete", status=result.state.value,
                detail="Approved change validated" if validation.resolved else "Approved change failed validation"))
        except Exception as exc:
            result.state, result.error = WorkflowState.FAILED, str(exc)
            result.events.append(WorkflowEvent(agent="orchestrator", action="error", status="FAILED", detail=str(exc)))
        result.acp_messages.extend(self.acp.messages[pending["message_end"]:])
        result.latency_ms = round((time.perf_counter() - pending["started"]) * 1000, 2)
        self._pending.pop(workflow_id, None)
        return result

    def reject(self, workflow_id: str, approver: str, comment: str = "") -> WorkflowResult:
        pending = self._pending.get(workflow_id)
        if not pending:
            raise KeyError(f"No pending approval for workflow {workflow_id}")
        result: WorkflowResult = pending["result"]
        approval = result.approval
        approval.status, approval.approver, approval.comment, approval.decided_at = (
            ApprovalStatus.REJECTED, approver, comment, utc_now())
        self.mcp.put(workflow_id, "human_approval", approval)
        result.state = WorkflowState.REJECTED
        result.events.append(WorkflowEvent(agent="human-approver", action="reject", status="REJECTED",
                                           detail=f"Rejected by {approver}: {comment or 'No comment'}"))
        result.events.append(WorkflowEvent(agent="orchestrator", action="stop", status="REJECTED",
                                           detail="Execution Agent was not called"))
        self._pending.pop(workflow_id, None)
        return result

    @staticmethod
    def _finish(result: WorkflowResult, started: float) -> WorkflowResult:
        result.latency_ms = round((time.perf_counter() - started) * 1000, 2)
        return result
