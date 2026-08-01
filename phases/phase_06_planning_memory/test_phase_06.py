from telecom_agent.models import WorkflowState
from telecom_agent.orchestrator import Orchestrator

def test_bounded_multistep_workflow_and_context():
    app=Orchestrator(); pending=app.resolve("ENT-5G-001")
    assert pending.state==WorkflowState.PENDING_APPROVAL
    result=app.approve(pending.workflow_id,"phase-06-test")
    assert result.state==WorkflowState.VALIDATED
    assert {event.agent for event in result.events}>={"diagnostic-agent","planning-agent","execution-agent","validation-agent"}
    assert "validation" in app.mcp.snapshot(result.workflow_id)["payload"]
