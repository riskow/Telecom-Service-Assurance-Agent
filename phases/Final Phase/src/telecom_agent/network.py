"""Safe simulated network twin used by the POC execution agent."""
from __future__ import annotations
from copy import deepcopy
from telecom_agent.models import Telemetry


DEFAULT_TELEMETRY = {
    "ENT-5G-001": Telemetry(service_id="ENT-5G-001", packet_loss_pct=8.4, latency_ms=142, cpu_pct=54, availability_pct=96.2),
    "ENT-5G-002": Telemetry(service_id="ENT-5G-002", packet_loss_pct=0.2, latency_ms=24, cpu_pct=42, availability_pct=99.99),
    "ENT-5G-003": Telemetry(service_id="ENT-5G-003", packet_loss_pct=1.1, latency_ms=61, cpu_pct=94, availability_pct=98.4),
    "ENT-5G-004": Telemetry(service_id="ENT-5G-004", latency_ms=185, metrics={"jitter_ms": 12}),
    "ENT-5G-005": Telemetry(service_id="ENT-5G-005", availability_pct=96.8),
    "ENT-5G-006": Telemetry(service_id="ENT-5G-006", metrics={"jitter_ms": 48}),
    "ENT-5G-007": Telemetry(service_id="ENT-5G-007", metrics={"link_flaps_per_hour": 9}),
    "ENT-5G-008": Telemetry(service_id="ENT-5G-008", metrics={"dns_failure_pct": 18}),
    "ENT-5G-009": Telemetry(service_id="ENT-5G-009", metrics={"auth_failure_pct": 14}),
    "ENT-5G-010": Telemetry(service_id="ENT-5G-010", metrics={"call_drop_pct": 7.5}),
    "ENT-5G-011": Telemetry(service_id="ENT-5G-011", metrics={"rsrp_dbm": -119}),
    "ENT-5G-012": Telemetry(service_id="ENT-5G-012", metrics={"interface_errors_per_min": 125}),
    "ENT-5G-013": Telemetry(service_id="ENT-5G-013", metrics={"queue_utilization_pct": 96}),
    "ENT-5G-014": Telemetry(service_id="ENT-5G-014", metrics={"battery_level_pct": 12}),
    "ENT-5G-015": Telemetry(service_id="ENT-5G-015", metrics={"bgp_drops_per_hour": 6}),
}


class SimulatedNetwork:
    """An isolated digital twin; it never connects to real network elements."""
    def __init__(self) -> None:
        self._state = deepcopy(DEFAULT_TELEMETRY)

    def telemetry(self, service_id: str) -> Telemetry:
        if service_id not in self._state:
            raise KeyError(f"Unknown service: {service_id}")
        return self._state[service_id].model_copy(deep=True)

    def services(self) -> list[Telemetry]:
        return [item.model_copy(deep=True) for item in self._state.values()]

    def apply(self, service_id: str, action: str, parameters: dict) -> str:
        item = self._state[service_id]
        if action == "reroute_traffic":
            item.route = str(parameters.get("route", "protected"))
            item.packet_loss_pct = 0.4
            item.latency_ms = 31
            item.availability_pct = 99.95
            return f"Traffic moved to {item.route} route"
        if action == "scale_capacity":
            item.cpu_pct = float(parameters.get("target_cpu_pct", 55))
            item.latency_ms = min(item.latency_ms, 35)
            item.availability_pct = 99.9
            return "Additional simulated capacity activated"
        if action == "normalize_metric":
            metric, target = str(parameters["metric"]), float(parameters["target"])
            if hasattr(item, metric):
                setattr(item, metric, target)
            else:
                item.metrics[metric] = target
            item.availability_pct = max(item.availability_pct, 99.9)
            return f"Simulated {metric} normalized to {target}"
        raise ValueError(f"Action is not allow-listed: {action}")

    def reset(self) -> None:
        self._state = deepcopy(DEFAULT_TELEMETRY)
