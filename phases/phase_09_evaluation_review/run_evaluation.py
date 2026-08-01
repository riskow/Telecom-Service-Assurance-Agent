"""Phase 9 compact autonomous-workflow evaluation harness."""
import json, statistics
from telecom_agent.models import WorkflowState
from telecom_agent.orchestrator import Orchestrator

CASES = [("ENT-5G-001", "HIGH_PACKET_LOSS", True), ("ENT-5G-003", "CPU_SATURATION", True),
         ("ENT-5G-002", None, True), ("UNKNOWN-999", None, False)]


def evaluate():
    rows=[]
    for service, anomaly, should_resolve in CASES:
        app=Orchestrator(); result=app.resolve(service)
        if result.state==WorkflowState.PENDING_APPROVAL: result=app.approve(result.workflow_id,"evaluation-harness")
        observed=result.anomaly.anomaly_type if result.anomaly else None
        rows.append({"service":service,"passed":observed==anomaly and (result.state==WorkflowState.VALIDATED)==should_resolve,
                     "latency_ms":result.latency_ms,"state":result.state.value})
    return {"quality":sum(x["passed"] for x in rows)/len(rows),"mean_latency_ms":statistics.mean(x["latency_ms"] for x in rows),"rows":rows}


if __name__ == "__main__": print(json.dumps(evaluate(),indent=2))
