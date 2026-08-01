"""Phase 8 latency and graceful-failure demonstration."""
import json
from telecom_agent.orchestrator import Orchestrator

if __name__ == "__main__":
    app = Orchestrator()
    for service in ["ENT-5G-001", "UNKNOWN-999"]:
        result = app.resolve(service)
        print(json.dumps({"service": service, "state": result.state.value, "latency_ms": result.latency_ms,
                          "error": result.error, "events": len(result.events)}, indent=2))
