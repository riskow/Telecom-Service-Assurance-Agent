import pytest
from telecom_agent.protocols.acp import ACPBroker
from telecom_agent.protocols.mcp import MCPContextStore


def test_mcp_context_is_workflow_scoped():
    store = MCPContextStore()
    store.create("wf-1", {"service_id": "ENT-5G-001"})
    store.put("wf-1", "metric", {"packet_loss": 8.4})
    assert store.snapshot("wf-1")["payload"]["metric"]["packet_loss"] == 8.4


def test_acp_routes_and_records_typed_message():
    broker = ACPBroker()
    broker.register("planner", lambda message: message["payload"]["value"] * 2)
    assert broker.send("diagnostic", "planner", "ANOMALY", {"value": 3}) == 6
    assert broker.messages[0]["type"] == "ANOMALY"


def test_acp_rejects_unknown_recipient():
    with pytest.raises(LookupError):
        ACPBroker().send("a", "missing", "TASK", {})
