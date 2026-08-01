import pytest
from telecom_agent.agents.execution_agent import ExecutionAgent
from telecom_agent.models import ApprovalStatus, HumanApproval, PlanStep, RemediationPlan
from telecom_agent.network import SimulatedNetwork


def plan(action="reroute_traffic"):
    return RemediationPlan(service_id="ENT-5G-001",anomaly_type="TEST",rationale="test",
        steps=[PlanStep(order=1,action=action,parameters={"route":"protected"},rollback="restore")])


def test_execution_blocks_missing_or_pending_human_approval():
    agent=ExecutionAgent(SimulatedNetwork())
    with pytest.raises(PermissionError,match="human approval"): agent.execute(plan())
    pending=HumanApproval(workflow_id="wf",service_id="ENT-5G-001",plan_summary="reroute")
    with pytest.raises(PermissionError,match="human approval"): agent.start(); agent.execute(plan(),pending)


def test_execution_accepts_matching_approved_authorization():
    approval=HumanApproval(workflow_id="wf",service_id="ENT-5G-001",plan_summary="reroute",
                           status=ApprovalStatus.APPROVED,approver="NOC Lead")
    assert ExecutionAgent(SimulatedNetwork()).execute(plan(),approval)[0].success


def test_execution_still_blocks_non_allow_list_action_after_approval():
    approval=HumanApproval(workflow_id="wf",service_id="ENT-5G-001",plan_summary="bad",
                           status=ApprovalStatus.APPROVED,approver="NOC Lead")
    with pytest.raises(PermissionError,match="non-allow-listed"):
        ExecutionAgent(SimulatedNetwork()).execute(plan("delete_router"),approval)
