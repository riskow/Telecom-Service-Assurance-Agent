"""Autonomous detect-plan-execute-validate workflow orchestration."""
from __future__ import annotations
import time
import uuid

from telecom_agent.agents.diagnostics_agent import DiagnosticAgent
from telecom_agent.agents.execution_agent import ExecutionAgent
from telecom_agent.agents.planning_agent import PlanningAgent
from telecom_agent.agents.validation_agent import ValidationAgent
from telecom_agent.models import WorkflowEvent, WorkflowResult, WorkflowState
from telecom_agent.network import SimulatedNetwork
from telecom_agent.knowledge import get_manuals
from telecom_agent.protocols.acp import ACPBroker
from telecom_agent.protocols.mcp import MCPContextStore


class Orchestrator:
    """Coordinates specialized agents and owns workflow sequencing."""
    def __init__(self, network: SimulatedNetwork | None = None) -> None:
        self.network = network or SimulatedNetwork()
        self.mcp = MCPContextStore()
        self.acp = ACPBroker()
        self.diagnostic = DiagnosticAgent(self.network)
        self.planning = PlanningAgent()
        self.execution = ExecutionAgent(self.network)
        self.validation = ValidationAgent(self.network)
        self._register_agents()

    def _register_agents(self) -> None:
        self.acp.register("planning-agent", lambda message: self.planning.plan(
            message["payload"]["anomaly"], message["payload"].get("manuals", [])))
        self.acp.register("execution-agent", lambda message: self.execution.execute(message["payload"]["plan"]))
        self.acp.register("validation-agent", lambda message: self.validation.validate(
            message["payload"]["anomaly"], message["payload"]["before"]))

    def resolve(self, service_id: str) -> WorkflowResult:
        started = time.perf_counter()
        message_start = len(self.acp.messages)
        # A failed workflow must not poison the next one. Restart each lifecycle
        # before dispatch while preserving the network state and protocol history.
        for agent in (self.diagnostic, self.planning, self.execution, self.validation):
            agent.start()
        workflow_id = str(uuid.uuid4())
        events: list[WorkflowEvent] = []
        self.mcp.create(workflow_id, {"workflow_id": workflow_id, "service_id": service_id, "schema": "mcp/1.0"})

        def event(agent: str, action: str, status: str, detail: str) -> None:
            events.append(WorkflowEvent(agent=agent, action=action, status=status, detail=detail))

        try:
            event("orchestrator", "dispatch", "RUNNING", f"Assigned telemetry inspection for {service_id}")
            before, anomaly = self.diagnostic.inspect(service_id)
            self.mcp.put(workflow_id, "telemetry_before", before)
            self.mcp.put(workflow_id, "anomaly", anomaly)
            if anomaly is None:
                event("diagnostic-agent", "detect", "HEALTHY", "No threshold breach detected")
                result = WorkflowResult(workflow_id=workflow_id, service_id=service_id,
                                        state=WorkflowState.VALIDATED, events=events)
                return self._finish(result, started)

            event("diagnostic-agent", "detect", "COMPLETED",
                  f"{anomaly.anomaly_type}: {anomaly.observed} exceeds {anomaly.threshold}")
            try:
                manuals = get_manuals(f"{anomaly.anomaly_type} {anomaly.metric} remediation")
                event("rag-retrieval", "get_manuals", "COMPLETED", f"Retrieved {len(manuals)} manual(s) using cosine similarity")
            except Exception as exc:
                manuals = []
                event("rag-retrieval", "get_manuals", "FALLBACK", f"Manual retrieval unavailable: {type(exc).__name__}")
            self.mcp.put(workflow_id, "manuals", manuals)
            plan = self.acp.send("diagnostic-agent", "planning-agent", "ANOMALY_DETECTED", {"anomaly": anomaly,"manuals":manuals})
            self.mcp.put(workflow_id, "plan", plan)
            event("planning-agent", "plan", "COMPLETED", plan.rationale)

            execution = self.acp.send("planning-agent", "execution-agent", "PLAN_APPROVED", {"plan": plan})
            self.mcp.put(workflow_id, "execution", execution)
            event("execution-agent", "execute", "COMPLETED", "; ".join(item.detail for item in execution))

            validation = self.acp.send("execution-agent", "validation-agent", "CHANGE_APPLIED",
                                       {"anomaly": anomaly, "before": before})
            self.mcp.put(workflow_id, "validation", validation)
            state = WorkflowState.VALIDATED if validation.resolved else WorkflowState.FAILED
            event("validation-agent", "validate", "COMPLETED" if validation.resolved else "FAILED",
                  "; ".join(validation.checks))
            event("orchestrator", "complete", state.value,
                  "Issue resolved autonomously" if validation.resolved else "Validation failed")
            result = WorkflowResult(workflow_id=workflow_id, service_id=service_id, state=state, anomaly=anomaly,
                                    plan=plan, execution=execution, validation=validation, events=events,
                                    acp_messages=list(self.acp.messages[message_start:]))
            return self._finish(result, started)
        except Exception as exc:
            event("orchestrator", "error", "FAILED", f"{type(exc).__name__}: {exc}")
            result = WorkflowResult(workflow_id=workflow_id, service_id=service_id, state=WorkflowState.FAILED,
                                    events=events, acp_messages=list(self.acp.messages[message_start:]), error=str(exc))
            return self._finish(result, started)

    @staticmethod
    def _finish(result: WorkflowResult, started: float) -> WorkflowResult:
        result.latency_ms = round((time.perf_counter() - started) * 1000, 2)
        return result
