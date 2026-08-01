import pytest
from telecom_agent.agents.execution_agent import ExecutionAgent
from telecom_agent.models import PlanStep, RemediationPlan
from telecom_agent.network import SimulatedNetwork


def test_execution_blocks_unapproved_action():
    plan = RemediationPlan(service_id="ENT-5G-001", anomaly_type="TEST", rationale="test",
                           steps=[PlanStep(order=1, action="delete_router", rollback="none")])
    with pytest.raises(PermissionError):
        ExecutionAgent(SimulatedNetwork()).execute(plan)
