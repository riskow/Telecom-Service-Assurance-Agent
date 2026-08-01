from telecom_agent.models import WorkflowState
from telecom_agent.orchestrator import Orchestrator


def test_packet_loss_is_resolved_end_to_end():
    result = Orchestrator().resolve("ENT-5G-001")
    assert result.state == WorkflowState.VALIDATED
    assert result.validation and result.validation.after.packet_loss_pct <= 2
    assert [message["recipient"] for message in result.acp_messages] == [
        "planning-agent", "execution-agent", "validation-agent"
    ]


def test_cpu_saturation_is_scaled_and_validated():
    result = Orchestrator().resolve("ENT-5G-003")
    assert result.validation and result.validation.resolved
    assert result.validation.after.cpu_pct == 55


def test_healthy_service_requires_no_change():
    result = Orchestrator().resolve("ENT-5G-002")
    assert result.state == WorkflowState.VALIDATED
    assert result.anomaly is None
    assert result.execution == []


def test_unknown_service_fails_safely():
    result = Orchestrator().resolve("UNKNOWN-999")
    assert result.state == WorkflowState.FAILED
    assert "Unknown service" in (result.error or "")
