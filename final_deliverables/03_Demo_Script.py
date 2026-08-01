"""Five forced interactions for the autonomous Telecom AI Agent Framework."""
from __future__ import annotations
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "phases" / "Final Phase"
sys.path.insert(0, str(ROOT / "src"))
from telecom_agent.orchestrator import Orchestrator  # noqa: E402


def run_demo() -> list[dict]:
    framework = Orchestrator()
    scenarios = ["ENT-5G-001", "ENT-5G-003", "ENT-5G-002", "UNKNOWN-999", "ENT-5G-001"]
    rows = []
    for number, service_id in enumerate(scenarios, 1):
        if number == 5:
            framework.network.reset()
        result = framework.resolve(service_id)
        if result.state.value == "PENDING_APPROVAL":
            result = framework.approve(result.workflow_id, "Demo NOC Engineer", "Approved for POC demonstration")
        rows.append({"interaction": number, "service_id": service_id, "state": result.state.value,
                     "anomaly": result.anomaly.model_dump(mode="json") if result.anomaly else None,
                     "plan": result.plan.model_dump(mode="json") if result.plan else None,
                     "execution": [item.model_dump() for item in result.execution],
                     "validation": result.validation.model_dump(mode="json") if result.validation else None,
                     "agent_events": [event.model_dump(mode="json") for event in result.events],
                     "acp_message_count": len(result.acp_messages), "error": result.error})
    return rows


if __name__ == "__main__":
    output = run_demo()
    target = Path(__file__).with_name("03_Demo_Output.json")
    target.write_text(json.dumps(output, indent=2, default=str), encoding="utf-8")
    print(json.dumps(output, indent=2, default=str))
    print(f"Saved {target}")
