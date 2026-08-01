"""Generates allow-listed remediation plans from detected anomalies."""
from telecom_agent.agents.base import BaseAgent
from telecom_agent.models import Anomaly, PlanStep, RemediationPlan


class PlanningAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("planning-agent")

    def plan(self, anomaly: Anomaly, manuals: list[dict] | None = None,
             response_style: str = "standard") -> RemediationPlan:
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
                target = anomaly.threshold - 1 if anomaly.observed > anomaly.threshold else anomaly.threshold + 1
                steps = [PlanStep(order=1, action="normalize_metric",
                                  parameters={"metric": anomaly.metric, "target": target},
                                  rollback="restore_previous_value")]
                rationale = f"{anomaly.metric} breached its threshold; apply the approved simulated normalization."
            rationale += f" Likely RCA from similar incidents: {anomaly.likely_rca}."
            if manuals:
                rationale += f" Grounded by manual {manuals[0].get('id', 'unknown')}: {manuals[0].get('title', 'telecom runbook')}."
            if response_style == "concise":
                rationale = (f"{anomaly.anomaly_type}: prepared allow-listed {steps[0].action} remediation. "
                             f"Likely RCA: {anomaly.likely_rca}.")
            elif response_style == "detailed":
                rationale += (f" Evidence: {anomaly.metric}={anomaly.observed} against threshold "
                              f"{anomaly.threshold}. Rollback: {steps[0].rollback}. "
                              f"Retrieved manuals: {len(manuals or [])}.")
            return RemediationPlan(service_id=anomaly.service_id, anomaly_type=anomaly.anomaly_type,
                                   rationale=rationale, steps=steps)
        return self.run_guarded(operation)
