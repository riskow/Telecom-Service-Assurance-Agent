"""Minimal local HTTP deployment for the Phase 8 service."""

from __future__ import annotations

import argparse
import json
import os
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .service import JsonlLogger, TelecomService


MAX_BODY_BYTES = 4096


class DeploymentServer(ThreadingHTTPServer):
    service: TelecomService


class RequestHandler(BaseHTTPRequestHandler):
    server: DeploymentServer

    def log_message(self, format: str, *args: object) -> None:
        # Access logging is captured as structured JSONL by the service.
        return

    def _send(self, status_code: int, body: dict) -> None:
        payload = json.dumps(body).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:  # noqa: N802 - required by BaseHTTPRequestHandler
        if self.path == "/health":
            self._send(200, {"status": "ok"})
        else:
            self._send(404, {"error": "Route not found."})

    def do_POST(self) -> None:  # noqa: N802 - required by BaseHTTPRequestHandler
        trace_id = str(uuid.uuid4())
        if self.path != "/investigate":
            self._send(404, {"trace_id": trace_id, "error": "Route not found."})
            return
        try:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length <= 0 or content_length > MAX_BODY_BYTES:
                raise ValueError("Request body must be between 1 and 4096 bytes.")
            body = json.loads(self.rfile.read(content_length).decode("utf-8"))
            if not isinstance(body, dict):
                raise ValueError("JSON body must be an object.")
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            self.server.service.log_http_error(trace_id, type(exc).__name__, 400)
            self._send(400, {"trace_id": trace_id, "error": "Invalid JSON request."})
            return

        result = self.server.service.investigate(body.get("query"), trace_id)
        self._send(result.status_code, result.body)


def build_server(host: str, port: int, log_path: Path) -> DeploymentServer:
    server = DeploymentServer((host, port), RequestHandler)
    server.service = TelecomService(JsonlLogger(log_path))
    return server


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Phase 8 local deployment")
    parser.add_argument("--host", default=os.getenv("PHASE8_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.getenv("PHASE8_PORT", "8508")))
    parser.add_argument(
        "--log-path",
        type=Path,
        default=Path(os.getenv("PHASE8_LOG_PATH", "logs/phase08.jsonl")),
    )
    args = parser.parse_args()
    server = build_server(args.host, args.port, args.log_path)
    print(f"Phase 8 service listening on http://{args.host}:{server.server_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopping Phase 8 service")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
