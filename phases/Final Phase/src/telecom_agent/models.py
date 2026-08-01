"""Shared contracts for the autonomous telecom agent framework."""
from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class WorkflowState(str, Enum):
    DETECTED = "DETECTED"
    PLANNED = "PLANNED"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    REJECTED = "REJECTED"
    EXECUTED = "EXECUTED"
    VALIDATED = "VALIDATED"
    FAILED = "FAILED"


class Telemetry(BaseModel):
    service_id: str
    packet_loss_pct: float = 0
    latency_ms: float = 0
    cpu_pct: float = 0
    availability_pct: float = 100
    route: str = "primary"
    metrics: dict[str, float] = Field(default_factory=dict)


class Anomaly(BaseModel):
    service_id: str
    anomaly_type: str
    severity: str
    metric: str
    observed: float
    threshold: float
    likely_rca: str = "No similar resolved incident found."
    similar_incidents: list[dict[str, Any]] = Field(default_factory=list)
    detected_at: datetime = Field(default_factory=utc_now)


class PlanStep(BaseModel):
    order: int
    action: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    rollback: str


class RemediationPlan(BaseModel):
    service_id: str
    anomaly_type: str
    rationale: str
    steps: list[PlanStep]


class ApprovalStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class HumanApproval(BaseModel):
    workflow_id: str
    service_id: str
    requested_by: str = "planning-agent"
    status: ApprovalStatus = ApprovalStatus.PENDING
    plan_summary: str
    approver: str | None = None
    comment: str = ""
    requested_at: datetime = Field(default_factory=utc_now)
    decided_at: datetime | None = None


class ExecutionRecord(BaseModel):
    step: int
    action: str
    success: bool
    detail: str


class ValidationResult(BaseModel):
    service_id: str
    resolved: bool
    before: Telemetry
    after: Telemetry
    checks: list[str]


class WorkflowEvent(BaseModel):
    agent: str
    action: str
    status: str
    detail: str
    timestamp: datetime = Field(default_factory=utc_now)


class WorkflowResult(BaseModel):
    workflow_id: str
    service_id: str
    state: WorkflowState
    anomaly: Anomaly | None = None
    plan: RemediationPlan | None = None
    approval: HumanApproval | None = None
    execution: list[ExecutionRecord] = Field(default_factory=list)
    validation: ValidationResult | None = None
    events: list[WorkflowEvent] = Field(default_factory=list)
    acp_messages: list[dict[str, Any]] = Field(default_factory=list)
    error: str | None = None
    latency_ms: float = 0


# Compatibility contracts retained for phase examples and external clients.
class Evidence(BaseModel):
    source: str
    summary: str
    data: dict[str, Any] = Field(default_factory=dict)


class AgentResponse(BaseModel):
    request_id: str
    service_id: str | None = None
    summary: str
    likely_root_cause: str | None = None
    confidence: float = 0.0
    evidence: list[Evidence] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    uncertainty: list[str] = Field(default_factory=list)
    escalated: bool = False
    escalation_team: str | None = None
    refused: bool = False
    trace: list[str] = Field(default_factory=list)
    latency_ms: float = 0.0
