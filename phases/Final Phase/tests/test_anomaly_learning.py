from telecom_agent.agents.diagnostics_agent import RULES, DiagnosticAgent
from telecom_agent.agents.validation_agent import ValidationAgent
from telecom_agent.incident_knowledge import IncidentKnowledgeStore
from telecom_agent.network import SimulatedNetwork
from telecom_agent.orchestrator import Orchestrator


def test_catalog_has_at_least_ten_additional_anomalies():
    assert len(RULES) >= 12
    network = SimulatedNetwork()
    detected = {DiagnosticAgent(network).inspect(f"ENT-5G-{number:03d}")[1].anomaly_type
                for number in range(1, 16) if number != 2}
    assert len(detected) >= 12


def test_diagnostic_retrieves_similar_history(tmp_path):
    store = IncidentKnowledgeStore(tmp_path / "incidents.json")
    _, anomaly = DiagnosticAgent(SimulatedNetwork(), store).inspect("ENT-5G-008")
    assert anomaly and anomaly.anomaly_type == "DNS_FAILURE_RATE"
    assert anomaly.similar_incidents
    assert "DNS" in anomaly.likely_rca


def test_validated_resolution_is_reused_as_future_rca(tmp_path):
    store = IncidentKnowledgeStore(tmp_path / "incidents.json")
    app = Orchestrator()
    app.incident_knowledge = store
    app.diagnostic.knowledge = store
    app.validation.knowledge = store
    pending = app.resolve("ENT-5G-012")
    assert pending.approval and pending.anomaly.similar_incidents
    result = app.approve(pending.workflow_id, "NOC Lead")
    assert result.validation and result.validation.resolved
    learned = store.similar("INTERFACE_ERRORS")
    assert any(case.get("workflow_id") == pending.workflow_id for case in learned)


def test_rejected_resolution_is_not_learned(tmp_path):
    store = IncidentKnowledgeStore(tmp_path / "incidents.json")
    app = Orchestrator()
    app.incident_knowledge = store
    app.diagnostic.knowledge = store
    app.validation.knowledge = store
    pending = app.resolve("ENT-5G-013")
    app.reject(pending.workflow_id, "NOC Lead")
    assert not store.path.exists()
