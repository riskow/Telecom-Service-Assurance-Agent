"""Phase 5 standalone MCP/ACP and tool-safety demonstration."""
from __future__ import annotations
from dataclasses import dataclass, field

TELEMETRY = {"ENT-5G-001": {"packet_loss_pct": 8.4, "cpu_pct": 54}}
ALLOWED_TOOLS = {"read_telemetry", "apply_simulated_reroute"}


def call_tool(name: str, service_id: str) -> dict:
    if name not in ALLOWED_TOOLS:
        raise PermissionError(f"Tool blocked: {name}")
    if service_id not in TELEMETRY:
        raise KeyError(service_id)
    if name == "read_telemetry":
        return dict(TELEMETRY[service_id])
    TELEMETRY[service_id]["packet_loss_pct"] = 0.4
    return {"changed": True, "target": "simulated-network"}


@dataclass
class Context:
    headers: dict
    payload: dict = field(default_factory=dict)


class Broker:
    def __init__(self): self.handlers, self.messages = {}, []
    def register(self, name, handler): self.handlers[name] = handler
    def send(self, sender, recipient, kind, payload):
        if recipient not in self.handlers: raise LookupError(recipient)
        message = {"sender": sender, "recipient": recipient, "type": kind, "payload": payload}
        self.messages.append(message); return self.handlers[recipient](message)


if __name__ == "__main__":
    context = Context(headers={"workflow_id": "phase-05"})
    broker = Broker(); broker.register("planner", lambda message: {"action": "apply_simulated_reroute"})
    context.payload["telemetry"] = call_tool("read_telemetry", "ENT-5G-001")
    print("ACP result:", broker.send("diagnostic", "planner", "ANOMALY", context.payload))
    try: call_tool("delete_router", "ENT-5G-001")
    except PermissionError as error: print("Expected blocked call:", error)
