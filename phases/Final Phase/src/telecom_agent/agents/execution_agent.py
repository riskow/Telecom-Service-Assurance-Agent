"""Executes allow-listed changes against the simulated network twin."""
from telecom_agent.agents.base import BaseAgent
from telecom_agent.models import ApprovalStatus, ExecutionRecord, HumanApproval, RemediationPlan
from telecom_agent.network import SimulatedNetwork


class ExecutionAgent(BaseAgent):
    ALLOWED_ACTIONS = {"reroute_traffic", "scale_capacity", "normalize_metric"}

    def __init__(self, network: SimulatedNetwork) -> None:
        super().__init__("execution-agent")
        self.network = network

    def execute(self, plan: RemediationPlan, approval: HumanApproval | None = None) -> list[ExecutionRecord]:
        def operation():
            if approval is None or approval.status != ApprovalStatus.APPROVED:
                raise PermissionError("Execution blocked: explicit human approval is required.")
            if approval.service_id != plan.service_id:
                raise PermissionError("Execution blocked: approval does not match the planned service.")
            records = []
            for step in sorted(plan.steps, key=lambda item: item.order):
                if step.action not in self.ALLOWED_ACTIONS:
                    raise PermissionError(f"Blocked non-allow-listed action: {step.action}")
                detail = self.network.apply(plan.service_id, step.action, step.parameters)
                records.append(ExecutionRecord(step=step.order, action=step.action, success=True, detail=detail))
            return records
        return self.run_guarded(operation)
