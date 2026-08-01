import json
from pathlib import Path
import sys
import threading
from urllib.error import HTTPError
from urllib.request import Request, urlopen


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from deployment_agent.server import build_server  # noqa: E402
from deployment_agent.service import JsonlLogger, TelecomService  # noqa: E402


def http_json(url: str, payload: dict | None = None) -> tuple[int, dict]:
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=3) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8"))


def test_local_deployment_health_and_investigation(tmp_path):
    server = build_server("127.0.0.1", 0, tmp_path / "events.jsonl")
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        assert http_json(f"{base}/health") == (200, {"status": "ok"})
        status, body = http_json(
            f"{base}/investigate", {"query": "Investigate ENT-5G-001"}
        )
        assert status == 200
        assert body["service_id"] == "ENT-5G-001"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_latency_and_trace_are_logged(tmp_path):
    logger = JsonlLogger(tmp_path / "events.jsonl")
    TelecomService(logger).investigate("Investigate ENT-5G-001", "trace-success")
    event = logger.read()[0]
    assert event["trace_id"] == "trace-success"
    assert event["latency_ms"] >= 0
    assert event["outcome"] == "success"
    assert event["trace"][-1] == "response.completed"


def test_dependency_failure_is_graceful_and_logged(tmp_path):
    logger = JsonlLogger(tmp_path / "events.jsonl")
    result = TelecomService(logger).investigate(
        "Investigate ENT-5G-001 simulate-provider-error", "trace-failure"
    )
    event = logger.read()[0]
    assert result.status_code == 503
    assert result.body["degraded_mode"] is True
    assert "manual_action" in result.body
    assert event["error_type"] == "ConnectionError"
    assert event["outcome"] == "dependency_failure"


def test_missing_service_id_returns_controlled_error(tmp_path):
    result = TelecomService(JsonlLogger(tmp_path / "events.jsonl")).investigate(
        "Investigate the service"
    )
    assert result.status_code == 400
    assert result.body["retryable"] is False


def test_unknown_service_returns_manual_validation(tmp_path):
    result = TelecomService(JsonlLogger(tmp_path / "events.jsonl")).investigate(
        "Investigate ENT-5G-999"
    )
    assert result.status_code == 404
    assert "manual validation" in result.body["error"]


def test_log_redacts_sensitive_values(tmp_path):
    logger = JsonlLogger(tmp_path / "events.jsonl")
    logger.write(
        {
            "event": "test",
            "message": "api_key=secret-value email noc@example.com phone 9876543210",
        }
    )
    content = logger.path.read_text(encoding="utf-8")
    assert "secret-value" not in content
    assert "noc@example.com" not in content
    assert "9876543210" not in content


def test_invalid_json_receives_http_400_and_error_log(tmp_path):
    log_path = tmp_path / "events.jsonl"
    server = build_server("127.0.0.1", 0, log_path)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        request = Request(
            f"http://127.0.0.1:{server.server_port}/investigate",
            data=b"not-json",
            headers={"Content-Type": "application/json"},
        )
        try:
            urlopen(request, timeout=3)
            raise AssertionError("Expected HTTP 400")
        except HTTPError as exc:
            assert exc.code == 400
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
    event = JsonlLogger(log_path).read()[0]
    assert event["event"] == "http.request_rejected"
    assert event["error_type"] == "JSONDecodeError"


def test_deployment_artifacts_are_present():
    for name in ["Dockerfile", "pyproject.toml", ".env.example", "run_local.py"]:
        assert (HERE / name).exists()
