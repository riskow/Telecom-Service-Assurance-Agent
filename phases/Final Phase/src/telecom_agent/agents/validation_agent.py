"""Validates remediation using post-change telemetry."""
from telecom_agent.agents.base import BaseAgent
from telecom_agent.models import Anomaly, Telemetry, ValidationResult
from telecom_agent.network import SimulatedNetwork
from telecom_agent.incident_knowledge import IncidentKnowledgeStore


class ValidationAgent(BaseAgent):
    def __init__(self, network: SimulatedNetwork, knowledge: IncidentKnowledgeStore | None = None) -> None:
        super().__init__("validation-agent")
        self.network = network
        self.knowledge = knowledge or IncidentKnowledgeStore()

    def validate(self, anomaly: Anomaly, before: Telemetry, workflow_id: str = "",
                 action: str = "") -> ValidationResult:
        def operation():
            after = self.network.telemetry(anomaly.service_id)
            before_value = getattr(before, anomaly.metric, before.metrics.get(anomaly.metric))
            after_value = getattr(after, anomaly.metric, after.metrics.get(anomaly.metric))
            resolved = after_value <= anomaly.threshold if anomaly.observed > anomaly.threshold else after_value >= anomaly.threshold
            checks = [f"{anomaly.metric} {before_value} -> {after_value}",
                      f"availability {before.availability_pct}% -> {after.availability_pct}%"]
            result = ValidationResult(service_id=anomaly.service_id, resolved=resolved, before=before,
                                      after=after, checks=checks)
            if resolved:
                self.knowledge.record({"workflow_id": workflow_id, "service_id": anomaly.service_id,
                    "anomaly_type": anomaly.anomaly_type, "rca": anomaly.likely_rca,
                    "action": action, "evidence": checks})
            return result
        return self.run_guarded(operation)
