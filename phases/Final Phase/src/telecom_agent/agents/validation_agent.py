"""Validates remediation using post-change telemetry."""
from telecom_agent.agents.base import BaseAgent
from telecom_agent.models import Anomaly, Telemetry, ValidationResult
from telecom_agent.network import SimulatedNetwork


class ValidationAgent(BaseAgent):
    def __init__(self, network: SimulatedNetwork) -> None:
        super().__init__("validation-agent")
        self.network = network

    def validate(self, anomaly: Anomaly, before: Telemetry) -> ValidationResult:
        def operation():
            after = self.network.telemetry(anomaly.service_id)
            if anomaly.metric == "packet_loss_pct":
                resolved = after.packet_loss_pct <= anomaly.threshold
                checks = [f"packet loss {before.packet_loss_pct}% -> {after.packet_loss_pct}%",
                          f"latency {before.latency_ms}ms -> {after.latency_ms}ms"]
            else:
                resolved = after.cpu_pct <= anomaly.threshold
                checks = [f"CPU {before.cpu_pct}% -> {after.cpu_pct}%",
                          f"availability {before.availability_pct}% -> {after.availability_pct}%"]
            return ValidationResult(service_id=anomaly.service_id, resolved=resolved, before=before,
                                    after=after, checks=checks)
        return self.run_guarded(operation)
