"""Compatibility facade over the autonomous orchestration service."""
from __future__ import annotations
import re
from telecom_agent.models import AgentResponse, Evidence, WorkflowState
from telecom_agent.orchestrator import Orchestrator


class Supervisor:
    def __init__(self, *_, **__) -> None:
        self.orchestrator = Orchestrator()
        self.memory = _MemoryCompatibility()

    def investigate(self, text: str, session_id: str = "default") -> AgentResponse:
        match = re.search(r"\b[A-Z]{2,5}-[A-Z0-9]+-\d{3,}\b", text.upper())
        if not match:
            return AgentResponse(request_id="clarification", summary="Provide a service ID, for example ENT-5G-001.",
                                 uncertainty=["Missing service identifier."], trace=["orchestrator:clarification"])
        result = self.orchestrator.resolve(match.group(0))
        if result.error:
            return AgentResponse(request_id=result.workflow_id, service_id=result.service_id,
                                 summary=f"Autonomous workflow failed safely: {result.error}", escalated=True,
                                 escalation_team="Network Operations", uncertainty=[result.error],
                                 trace=[f"{e.agent}:{e.status.lower()}" for e in result.events], latency_ms=result.latency_ms)
        cause = result.anomaly.anomaly_type.replace("_", " ").title() if result.anomaly else "No anomaly detected"
        summary = (f"{result.service_id} was resolved autonomously and validated."
                   if result.state == WorkflowState.VALIDATED and result.anomaly else
                   f"{result.service_id} is healthy; no remediation was required.")
        evidence = [Evidence(source=e.agent, summary=e.detail, data={"action": e.action, "status": e.status})
                    for e in result.events]
        return AgentResponse(request_id=result.workflow_id, service_id=result.service_id, summary=summary,
                             likely_root_cause=cause, confidence=1.0 if result.state == WorkflowState.VALIDATED else 0.0,
                             evidence=evidence, recommendations=["Continue telemetry monitoring."],
                             escalated=result.state == WorkflowState.FAILED,
                             escalation_team="Network Operations" if result.state == WorkflowState.FAILED else None,
                             trace=[f"{e.agent}:{e.status.lower()}" for e in result.events], latency_ms=result.latency_ms)


class _MemoryCompatibility:
    def reset(self, *_): pass
    def store_feedback(self, *_): pass
    def preference(self, *_): return "standard"
