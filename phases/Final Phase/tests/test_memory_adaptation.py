from telecom_agent.agents.planning_agent import PlanningAgent
from telecom_agent.memory import MemoryStore, SHORT_TERM_LIMIT
from telecom_agent.models import Anomaly


def test_short_term_context_is_bounded_and_resettable(tmp_path):
    memory = MemoryStore(tmp_path / "memory.json")
    for number in range(SHORT_TERM_LIMIT + 3):
        memory.add_turn("noc-1", "user", f"turn {number}", "ENT-5G-001")
    assert len(memory.history("noc-1")) == SHORT_TERM_LIMIT
    assert memory.last_service_id("noc-1") == "ENT-5G-001"
    memory.reset("noc-1", "short")
    assert memory.history("noc-1") == []


def test_feedback_persists_and_full_reset_removes_it(tmp_path):
    path = tmp_path / "memory.json"
    memory = MemoryStore(path)
    change = memory.store_feedback("noc-1", "workflow-1", 4, "Please be concise")
    assert change == {"before": "standard", "after": "concise",
                      "explanation": "Operator requested shorter planning explanations."}
    assert MemoryStore(path).preference("noc-1") == "concise"
    memory.reset("noc-1", "short")
    assert memory.preference("noc-1") == "concise"
    memory.reset("noc-1", "all")
    assert memory.preference("noc-1") == "standard"


def test_adaptation_changes_explanation_but_not_safe_plan():
    anomaly = Anomaly(service_id="ENT-5G-001", anomaly_type="HIGH_PACKET_LOSS",
                      severity="MAJOR", metric="packet_loss_pct", observed=8.2, threshold=2.0)
    agent = PlanningAgent()
    concise = agent.plan(anomaly, [], "concise")
    detailed = agent.plan(anomaly, [], "detailed")
    assert concise.rationale != detailed.rationale
    assert concise.steps == detailed.steps
    assert "Evidence:" in detailed.rationale
