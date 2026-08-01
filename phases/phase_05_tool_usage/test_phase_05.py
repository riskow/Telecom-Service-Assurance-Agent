import pytest
from run_demo import Broker, Context, call_tool

def test_mcp_context_and_acp_routing():
    context=Context(headers={"workflow_id":"test"}); context.payload["x"]=1
    broker=Broker(); broker.register("planner",lambda message: message["payload"]["x"])
    assert broker.send("diagnostic","planner","ANOMALY",context.payload)==1

def test_unknown_tool_is_blocked():
    with pytest.raises(PermissionError): call_tool("delete_router","ENT-5G-001")
