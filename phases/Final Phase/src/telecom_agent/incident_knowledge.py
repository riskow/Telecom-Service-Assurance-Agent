"""Small persistent knowledge base of validated incidents and their RCA."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PATH = ROOT / "data" / "learned_rca.json"

SEED_CASES = [
    {"anomaly_type": "HIGH_PACKET_LOSS", "rca": "Congested primary transport path", "action": "reroute_traffic"},
    {"anomaly_type": "CPU_SATURATION", "rca": "Traffic growth exhausted available compute", "action": "scale_capacity"},
    {"anomaly_type": "HIGH_LATENCY", "rca": "Overloaded forwarding queue", "action": "normalize_metric"},
    {"anomaly_type": "DNS_FAILURE_RATE", "rca": "Unhealthy DNS resolver pool", "action": "normalize_metric"},
    {"anomaly_type": "RAN_SIGNAL_DEGRADATION", "rca": "Radio interference or antenna degradation", "action": "normalize_metric"},
    {"anomaly_type": "LOW_AVAILABILITY", "rca": "Repeated upstream service interruption", "action": "normalize_metric"},
    {"anomaly_type": "HIGH_JITTER", "rca": "Unstable queue scheduling on the active path", "action": "normalize_metric"},
    {"anomaly_type": "LINK_FLAPPING", "rca": "Unstable optic or peer interface", "action": "normalize_metric"},
    {"anomaly_type": "AUTH_FAILURE_RATE", "rca": "Identity service saturation or configuration drift", "action": "normalize_metric"},
    {"anomaly_type": "CALL_DROP_RATE", "rca": "Radio handover or transport degradation", "action": "normalize_metric"},
    {"anomaly_type": "INTERFACE_ERRORS", "rca": "Faulty optic, cable, or duplex mismatch", "action": "normalize_metric"},
    {"anomaly_type": "QUEUE_CONGESTION", "rca": "Sustained traffic exceeded queue capacity", "action": "normalize_metric"},
    {"anomaly_type": "LOW_BATTERY", "rca": "Mains failure depleted site battery", "action": "normalize_metric"},
    {"anomaly_type": "BGP_INSTABILITY", "rca": "Peer reachability or routing policy instability", "action": "normalize_metric"},
]


class IncidentKnowledgeStore:
    def __init__(self, path: Path = DEFAULT_PATH) -> None:
        self.path = path

    def _learned(self) -> list[dict[str, Any]]:
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return []

    def similar(self, anomaly_type: str, limit: int = 3) -> list[dict[str, Any]]:
        terms = set(anomaly_type.lower().split("_"))
        ranked = []
        for case in SEED_CASES + self._learned():
            case_terms = set(case["anomaly_type"].lower().split("_"))
            score = 1.0 if case["anomaly_type"] == anomaly_type else len(terms & case_terms) / len(terms | case_terms)
            if score:
                ranked.append((score, case))
        return [{**case, "score": round(score, 3)} for score, case in sorted(ranked, key=lambda x: x[0], reverse=True)[:limit]]

    def record(self, record: dict[str, Any]) -> None:
        learned = self._learned()
        if any(item.get("workflow_id") == record.get("workflow_id") for item in learned):
            return
        learned.append(record)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(learned[-200:], indent=2), encoding="utf-8")
        temporary.replace(self.path)
