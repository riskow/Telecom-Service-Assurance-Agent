"""Phase 2 deterministic telemetry diagnostic agent."""
from __future__ import annotations
from typing import Any


def generate_response(user_input: str | dict[str, Any]) -> dict[str, Any]:
    """Accept a telemetry mapping and detect one threshold breach."""
    if isinstance(user_input, str):
        return {"status": "LIMITATION", "message": "Structured telemetry is required.",
                "limitations": ["No natural-language parsing", "No remediation capability"]}
    required = {"service_id", "packet_loss_pct", "cpu_pct"}
    if not required.issubset(user_input):
        return {"status": "ERROR", "message": f"Missing fields: {sorted(required - set(user_input))}"}
    if float(user_input["packet_loss_pct"]) > 2:
        anomaly = "HIGH_PACKET_LOSS"
    elif float(user_input["cpu_pct"]) > 85:
        anomaly = "CPU_SATURATION"
    else:
        anomaly = None
    return {"service_id": user_input["service_id"], "status": "ANOMALY" if anomaly else "HEALTHY",
            "anomaly": anomaly, "limitations": ["Fixed thresholds", "Detection only"]}


if __name__ == "__main__":
    import json
    sample = {"service_id": "ENT-5G-001", "packet_loss_pct": 8.4, "cpu_pct": 54}
    print(json.dumps(generate_response(sample), indent=2))
