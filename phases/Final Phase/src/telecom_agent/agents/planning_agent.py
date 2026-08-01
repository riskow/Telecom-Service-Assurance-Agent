"""Generates allow-listed remediation plans from detected anomalies."""
from telecom_agent.agents.base import BaseAgent
from telecom_agent.models import Anomaly, PlanStep, RemediationPlan


class PlanningAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("planning-agent")

    def plan(self, anomaly: Anomaly, manuals: list[dict] | None = None) -> RemediationPlan:
        def operation():
            if anomaly.anomaly_type == "HIGH_PACKET_LOSS":
                steps = [PlanStep(order=1, action="reroute_traffic", parameters={"route": "protected"},
                                  rollback="restore_primary_route")]
                rationale = "Packet loss exceeds the service threshold; use the protected route."
            elif anomaly.anomaly_type == "CPU_SATURATION":
                steps = [PlanStep(order=1, action="scale_capacity", parameters={"target_cpu_pct": 55},
                                  rollback="remove_temporary_capacity")]
                rationale = "CPU exceeds the safe operating threshold; add temporary capacity."
            else:
                raise ValueError(f"No approved plan template for {anomaly.anomaly_type}")
            if manuals:
                rationale += f" Grounded by manual {manuals[0].get('id', 'unknown')}: {manuals[0].get('title', 'telecom runbook')}."
            return RemediationPlan(service_id=anomaly.service_id, anomaly_type=anomaly.anomaly_type,
                                   rationale=rationale, steps=steps)
        return self.run_guarded(operation)
