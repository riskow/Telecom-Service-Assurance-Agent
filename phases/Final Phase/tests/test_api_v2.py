from fastapi.testclient import TestClient
from telecom_agent.api.app import app


def test_health_and_workflow_api():
    client = TestClient(app)
    assert client.get("/health").json()["network_mode"] == "simulated"
    response = client.post("/workflows/resolve", json={"service_id": "ENT-5G-001"})
    assert response.status_code == 200
    assert response.json()["state"] == "PENDING_APPROVAL"
    workflow_id=response.json()["workflow_id"]
    assert client.get("/approvals").json()[0]["workflow_id"]==workflow_id
    approved=client.post(f"/workflows/{workflow_id}/approve",json={"approver":"NOC Lead","comment":"Reviewed"})
    assert approved.status_code==200 and approved.json()["state"]=="VALIDATED"
    assert client.get("/approvals").json()==[]
    assert client.get("/agents").status_code == 200
    assert client.get("/workflows").json()


def test_frontend_and_static_assets_are_served():
    client = TestClient(app)
    assert "Telecom AI Agent Framework" in client.get("/").text
    assert client.get("/static/css/style.css").status_code == 200
    assert client.get("/static/css/approvals.css").status_code == 200
    assert client.get("/static/css/memory.css").status_code == 200
    assert client.get("/static/js/dashboard.js").status_code == 200
    assert client.get("/static/images/network-mark.svg").status_code == 200


def test_multi_turn_context_feedback_and_reset():
    client = TestClient(app)
    client.post("/network/reset")
    session = "api-memory-test"
    client.delete(f"/memory/{session}?scope=all")
    first = client.post("/assistant/message", json={
        "session_id": session, "message": "Investigate ENT-5G-001"})
    assert first.status_code == 200
    assert first.json()["resolved_service_id"] == "ENT-5G-001"
    assert first.json()["memory_used"] is False
    workflow_id = first.json()["workflow"]["workflow_id"]

    feedback = client.post("/feedback", json={"session_id": session,
        "workflow_id": workflow_id, "rating": 4, "comment": "Please give more evidence and detail"})
    assert feedback.status_code == 200
    assert feedback.json()["before"] == "standard"
    assert feedback.json()["after"] == "detailed"

    follow_up = client.post("/assistant/message", json={
        "session_id": session, "message": "What about it?"})
    assert follow_up.status_code == 200
    assert follow_up.json()["memory_used"] is True
    assert follow_up.json()["resolved_service_id"] == "ENT-5G-001"
    assert follow_up.json()["response_style"] == "detailed"
    assert "Evidence:" in follow_up.json()["workflow"]["plan"]["rationale"]

    assert client.delete(f"/memory/{session}?scope=short").status_code == 200
    snapshot = client.get(f"/memory/{session}").json()
    assert snapshot["short_term_turns"] == []
    assert snapshot["response_style"] == "detailed"
