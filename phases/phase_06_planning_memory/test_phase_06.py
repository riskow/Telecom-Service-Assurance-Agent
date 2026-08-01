from telecom_agent.models import WorkflowState
from telecom_agent.orchestrator import Orchestrator

def test_bounded_multistep_workflow_and_context():
    app=Orchestrator(); result=app.resolve("ENT-5G-001")
    assert result.state==WorkflowState.VALIDATED
    assert {event.agent for event in result.events}>={"diagnostic-agent","planning-agent","execution-agent","validation-agent"}
    assert "validation" in app.mcp.snapshot(result.workflow_id)["payload"]
