"""Telemetry monitoring and deterministic anomaly detection."""
from __future__ import annotations
from telecom_agent.agents.base import BaseAgent
from telecom_agent.models import Anomaly, Telemetry
from telecom_agent.network import SimulatedNetwork


class DiagnosticAgent(BaseAgent):
    def __init__(self, network: SimulatedNetwork) -> None:
        super().__init__("diagnostic-agent")
        self.network = network

    def inspect(self, service_id: str) -> tuple[Telemetry, Anomaly | None]:
        def operation():
            telemetry = self.network.telemetry(service_id)
            if telemetry.packet_loss_pct > 2:
                return telemetry, Anomaly(service_id=service_id, anomaly_type="HIGH_PACKET_LOSS", severity="MAJOR",
                                          metric="packet_loss_pct", observed=telemetry.packet_loss_pct, threshold=2)
            if telemetry.cpu_pct > 85:
                return telemetry, Anomaly(service_id=service_id, anomaly_type="CPU_SATURATION", severity="MAJOR",
                                          metric="cpu_pct", observed=telemetry.cpu_pct, threshold=85)
            return telemetry, None
        return self.run_guarded(operation)


# Backward-compatible name used by early phase material.
DiagnosticsAgent = DiagnosticAgent
