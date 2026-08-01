"""Compatibility facade over the autonomous orchestration service."""
from __future__ import annotations
import re
from telecom_agent.models import AgentResponse, Evidence, WorkflowState
from telecom_agent.orchestrator import Orchestrator


class Supervisor:
    def __init__(self, *_, **__) -> None:
        self.orchestrator = Orchestrator()
        self.memory = self.orchestrator.memory

    def investigate(self, text: str, session_id: str = "default") -> AgentResponse:
        match = re.search(r"\b[A-Z]{2,5}-[A-Z0-9]+-\d{3,}\b", text.upper())
        service_id = match.group(0) if match else self.memory.last_service_id(session_id)
        if not service_id:
            self.memory.add_turn(session_id, "user", text)
            return AgentResponse(request_id="clarification", summary="Provide a service ID, for example ENT-5G-001.",
                                 uncertainty=["Missing service identifier."], trace=["orchestrator:clarification"])
        self.memory.add_turn(session_id, "user", text, service_id)
        result = self.orchestrator.resolve(service_id, session_id)
        if result.error:
            return AgentResponse(request_id=result.workflow_id, service_id=result.service_id,
                                 summary=f"Autonomous workflow failed safely: {result.error}", escalated=True,
                                 escalation_team="Network Operations", uncertainty=[result.error],
                                 trace=[f"{e.agent}:{e.status.lower()}" for e in result.events], latency_ms=result.latency_ms)
        cause = result.anomaly.anomaly_type.replace("_", " ").title() if result.anomaly else "No anomaly detected"
        summary = (f"{result.service_id} has a remediation plan awaiting human approval."
                   if result.state == WorkflowState.PENDING_APPROVAL else
                   f"{result.service_id} was resolved and validated."
                   if result.state == WorkflowState.VALIDATED and result.anomaly else
                   f"{result.service_id} is healthy; no remediation was required.")
        self.memory.add_turn(session_id, "assistant", summary, result.service_id)
        evidence = [Evidence(source=e.agent, summary=e.detail, data={"action": e.action, "status": e.status})
                    for e in result.events]
        return AgentResponse(request_id=result.workflow_id, service_id=result.service_id, summary=summary,
                             likely_root_cause=cause, confidence=1.0 if result.state == WorkflowState.VALIDATED else 0.0,
                             evidence=evidence, recommendations=["Continue telemetry monitoring."],
                             escalated=result.state == WorkflowState.FAILED,
                             escalation_team="Network Operations" if result.state == WorkflowState.FAILED else None,
                             trace=[f"{e.agent}:{e.status.lower()}" for e in result.events], latency_ms=result.latency_ms)
