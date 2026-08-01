"""Telemetry monitoring and deterministic anomaly detection."""
from __future__ import annotations
from telecom_agent.agents.base import BaseAgent
from telecom_agent.models import Anomaly, Telemetry
from telecom_agent.network import SimulatedNetwork
from telecom_agent.incident_knowledge import IncidentKnowledgeStore


RULES = [
    ("HIGH_PACKET_LOSS", "packet_loss_pct", "gt", 2), ("CPU_SATURATION", "cpu_pct", "gt", 85),
    ("HIGH_LATENCY", "latency_ms", "gt", 120), ("LOW_AVAILABILITY", "availability_pct", "lt", 99),
    ("HIGH_JITTER", "jitter_ms", "gt", 30), ("LINK_FLAPPING", "link_flaps_per_hour", "gt", 5),
    ("DNS_FAILURE_RATE", "dns_failure_pct", "gt", 5), ("AUTH_FAILURE_RATE", "auth_failure_pct", "gt", 5),
    ("CALL_DROP_RATE", "call_drop_pct", "gt", 3), ("RAN_SIGNAL_DEGRADATION", "rsrp_dbm", "lt", -110),
    ("INTERFACE_ERRORS", "interface_errors_per_min", "gt", 50),
    ("QUEUE_CONGESTION", "queue_utilization_pct", "gt", 85),
    ("LOW_BATTERY", "battery_level_pct", "lt", 20), ("BGP_INSTABILITY", "bgp_drops_per_hour", "gt", 2),
]


class DiagnosticAgent(BaseAgent):
    def __init__(self, network: SimulatedNetwork, knowledge: IncidentKnowledgeStore | None = None) -> None:
        super().__init__("diagnostic-agent")
        self.network = network
        self.knowledge = knowledge or IncidentKnowledgeStore()

    def inspect(self, service_id: str) -> tuple[Telemetry, Anomaly | None]:
        def operation():
            telemetry = self.network.telemetry(service_id)
            for anomaly_type, metric, comparison, threshold in RULES:
                observed = getattr(telemetry, metric, telemetry.metrics.get(metric))
                if observed is None:
                    continue
                breached = observed > threshold if comparison == "gt" else observed < threshold
                if breached:
                    history = self.knowledge.similar(anomaly_type)
                    rca = history[0]["rca"] if history else "No similar resolved incident found."
                    return telemetry, Anomaly(service_id=service_id, anomaly_type=anomaly_type, severity="MAJOR",
                        metric=metric, observed=observed, threshold=threshold, likely_rca=rca,
                        similar_incidents=history)
            return telemetry, None
        return self.run_guarded(operation)


# Backward-compatible name used by early phase material.
DiagnosticsAgent = DiagnosticAgent
