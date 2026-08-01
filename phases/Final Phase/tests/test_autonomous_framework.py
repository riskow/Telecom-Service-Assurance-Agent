from telecom_agent.models import WorkflowState
from telecom_agent.orchestrator import Orchestrator


def test_packet_loss_waits_for_human_then_executes_and_validates():
    app=Orchestrator(); pending=app.resolve("ENT-5G-001")
    assert pending.state==WorkflowState.PENDING_APPROVAL
    assert pending.execution==[] and app.network.telemetry("ENT-5G-001").packet_loss_pct==8.4
    result=app.approve(pending.workflow_id,"NOC Lead")
    assert result.state==WorkflowState.VALIDATED
    assert result.validation and result.validation.after.packet_loss_pct<=2
    assert [message["recipient"] for message in result.acp_messages]==[
        "planning-agent","human-approval","execution-agent","validation-agent"]


def test_cpu_plan_requires_approval_before_scaling():
    app=Orchestrator(); pending=app.resolve("ENT-5G-003")
    assert app.network.telemetry("ENT-5G-003").cpu_pct==94
    result=app.approve(pending.workflow_id,"Change Manager")
    assert result.validation and result.validation.resolved
    assert result.validation.after.cpu_pct==55


def test_rejection_never_calls_execution_agent():
    app=Orchestrator(); pending=app.resolve("ENT-5G-001")
    result=app.reject(pending.workflow_id,"NOC Lead","Risk too high")
    assert result.state==WorkflowState.REJECTED and result.execution==[]
    assert app.network.telemetry("ENT-5G-001").route=="primary"


def test_healthy_service_requires_no_approval_or_change():
    result=Orchestrator().resolve("ENT-5G-002")
    assert result.state==WorkflowState.VALIDATED and result.anomaly is None and result.approval is None


def test_unknown_service_fails_safely():
    result=Orchestrator().resolve("UNKNOWN-999")
    assert result.state==WorkflowState.FAILED and "Unknown service" in (result.error or "")
