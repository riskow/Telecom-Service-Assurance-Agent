"""Deployment-safe request handling, tracing, and structured logging."""

from __future__ import annotations

import json
import re
import threading
import time
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


SERVICE_PATTERN = re.compile(r"\b[A-Z]{3}-[A-Z0-9]+-\d{3}\b", re.IGNORECASE)
SENSITIVE_PATTERNS = [
    re.compile(r"(?i)(api[_ -]?key|password|token|secret)\s*[:=]\s*\S+"),
    re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    re.compile(r"\b(?:\+?91[- ]?)?[6-9]\d{9}\b"),
]
MAX_QUERY_LENGTH = 500

DUMMY_SERVICES = {
    "ENT-5G-001": {
        "status": "Degraded",
        "cause": "Transport congestion",
        "confidence": 0.86,
        "action": "Escalate to the Transport team with KPI and alarm evidence.",
    },
    "ENT-FIBER-002": {
        "status": "Operational",
        "cause": "No active fault identified",
        "confidence": 0.94,
        "action": "Continue monitoring.",
    },
}


@dataclass(frozen=True)
class ServiceResult:
    status_code: int
    body: dict


class JsonlLogger:
    """Append sanitized structured events to a local JSONL file."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    @staticmethod
    def sanitize(value: object) -> object:
        text = json.dumps(value, default=str)
        for pattern in SENSITIVE_PATTERNS:
            text = pattern.sub("[REDACTED]", text)
        return json.loads(text)

    def write(self, event: dict) -> None:
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            **event,
        }
        clean = self.sanitize(record)
        with self._lock, self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(clean, separators=(",", ":")) + "\n")

    def read(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines()]


class TelecomService:
    """Handle investigations with finite tracing and graceful fallbacks."""

    def __init__(self, logger: JsonlLogger) -> None:
        self.logger = logger

    def investigate(self, query: object, trace_id: str | None = None) -> ServiceResult:
        started = time.perf_counter()
        request_id = trace_id or str(uuid.uuid4())
        trace = ["request.received"]
        service_id: str | None = None
        outcome = "error"
        error_type: str | None = None
        status_code = 500
        try:
            if not isinstance(query, str) or not query.strip():
                raise ValueError("query must be a non-empty string")
            if len(query) > MAX_QUERY_LENGTH:
                raise ValueError(f"query must not exceed {MAX_QUERY_LENGTH} characters")
            trace.append("input.validated")

            match = SERVICE_PATTERN.search(query)
            if not match:
                outcome = "rejected"
                status_code = 400
                trace.append("input.service_id_missing")
                return ServiceResult(
                    status_code,
                    {
                        "trace_id": request_id,
                        "error": "A service ID is required, for example ENT-5G-001.",
                        "retryable": False,
                    },
                )
            service_id = match.group(0).upper()

            lowered = query.lower()
            if "simulate-timeout" in lowered:
                raise TimeoutError("simulated diagnostics timeout")
            if "simulate-provider-error" in lowered:
                raise ConnectionError("simulated diagnostics provider failure")

            record = DUMMY_SERVICES.get(service_id)
            if not record:
                outcome = "not_found"
                status_code = 404
                trace.append("diagnostics.record_missing")
                return ServiceResult(
                    status_code,
                    {
                        "trace_id": request_id,
                        "service_id": service_id,
                        "error": "No approved record was found; use manual validation.",
                        "retryable": False,
                    },
                )

            trace.extend(["diagnostics.record_read", "response.completed"])
            outcome = "success"
            status_code = 200
            return ServiceResult(
                status_code,
                {
                    "trace_id": request_id,
                    "service_id": service_id,
                    **record,
                    "degraded_mode": False,
                },
            )
        except ValueError as exc:
            error_type = type(exc).__name__
            outcome = "rejected"
            status_code = 400
            trace.append("input.rejected")
            return ServiceResult(
                status_code,
                {"trace_id": request_id, "error": str(exc), "retryable": False},
            )
        except (TimeoutError, ConnectionError) as exc:
            error_type = type(exc).__name__
            outcome = "dependency_failure"
            status_code = 503
            trace.extend(["diagnostics.failed", "fallback.manual_escalation"])
            return ServiceResult(
                status_code,
                {
                    "trace_id": request_id,
                    "service_id": service_id,
                    "error": "Diagnostics are temporarily unavailable.",
                    "retryable": True,
                    "degraded_mode": True,
                    "manual_action": "Escalate to the NOC lead and validate in the source system.",
                },
            )
        except Exception as exc:  # Last-resort boundary; internal detail stays in the log.
            error_type = type(exc).__name__
            outcome = "internal_failure"
            status_code = 500
            trace.extend(["request.failed", "fallback.safe_response"])
            return ServiceResult(
                status_code,
                {
                    "trace_id": request_id,
                    "error": "The request could not be completed safely.",
                    "retryable": False,
                    "degraded_mode": True,
                },
            )
        finally:
            self.logger.write(
                {
                    "event": "investigation.completed",
                    "trace_id": request_id,
                    "service_id": service_id,
                    "outcome": outcome,
                    "http_status": status_code,
                    "latency_ms": round((time.perf_counter() - started) * 1000, 3),
                    "error_type": error_type,
                    "trace": trace,
                }
            )

    def log_http_error(self, trace_id: str, error_type: str, status_code: int) -> None:
        self.logger.write(
            {
                "event": "http.request_rejected",
                "trace_id": trace_id,
                "outcome": "rejected",
                "http_status": status_code,
                "latency_ms": 0.0,
                "error_type": error_type,
                "trace": ["http.received", "http.rejected"],
            }
        )
