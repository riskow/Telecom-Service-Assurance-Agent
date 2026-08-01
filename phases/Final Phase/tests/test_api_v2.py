from fastapi.testclient import TestClient
from telecom_agent.api.app import app


def test_health_and_workflow_api():
    client = TestClient(app)
    assert client.get("/health").json()["network_mode"] == "simulated"
    response = client.post("/workflows/resolve", json={"service_id": "ENT-5G-001"})
    assert response.status_code == 200
    assert response.json()["state"] == "VALIDATED"
    assert client.get("/agents").status_code == 200
    assert client.get("/workflows").json()


def test_frontend_and_static_assets_are_served():
    client = TestClient(app)
    assert "Telecom AI Agent Framework" in client.get("/").text
    assert client.get("/static/css/style.css").status_code == 200
    assert client.get("/static/js/dashboard.js").status_code == 200
    assert client.get("/static/images/network-mark.svg").status_code == 200
