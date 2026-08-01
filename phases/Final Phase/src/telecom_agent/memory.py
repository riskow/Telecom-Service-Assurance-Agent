"""Bounded conversation memory and feedback-driven operator preferences."""
from __future__ import annotations
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Lock
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PATH = ROOT / "data" / "operator_memory.json"
SHORT_TERM_LIMIT = 12
SHORT_TERM_TTL = timedelta(minutes=30)
FEEDBACK_LIMIT = 100


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class MemoryStore:
    """Short-term turns stay in memory; explicit feedback preferences persist to JSON."""
    def __init__(self, path: Path = DEFAULT_PATH) -> None:
        self.path = path
        self._turns: dict[str, list[dict[str, str]]] = {}
        self._lock = Lock()
        self._long_term = self._load()

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {"sessions": {}}
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {"sessions": {}}

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(self._long_term, indent=2), encoding="utf-8")
        temporary.replace(self.path)

    def add_turn(self, session_id: str, role: str, content: str, service_id: str | None = None) -> None:
        self._expire(session_id)
        turns = self._turns.setdefault(session_id, [])
        turns.append({"role": role, "content": content, "service_id": service_id or "", "timestamp": now_iso()})
        self._turns[session_id] = turns[-SHORT_TERM_LIMIT:]

    def _expire(self, session_id: str) -> None:
        cutoff = datetime.now(timezone.utc) - SHORT_TERM_TTL
        self._turns[session_id] = [turn for turn in self._turns.get(session_id, [])
                                   if datetime.fromisoformat(turn["timestamp"]) >= cutoff]

    def history(self, session_id: str) -> list[dict[str, str]]:
        self._expire(session_id)
        return list(self._turns.get(session_id, []))

    def last_service_id(self, session_id: str) -> str | None:
        for turn in reversed(self.history(session_id)):
            if turn.get("service_id"):
                return turn["service_id"]
        return None

    def preference(self, session_id: str) -> str:
        return self._long_term.get("sessions", {}).get(session_id, {}).get("response_style", "standard")

    def store_feedback(self, session_id: str, workflow_id: str, rating: int, comment: str) -> dict[str, str]:
        if rating not in range(1, 6):
            raise ValueError("rating must be between 1 and 5")
        before = self.preference(session_id)
        lowered = comment.lower()
        if any(term in lowered for term in ("concise", "short", "brief", "less detail")):
            after = "concise"
            reason = "Operator requested shorter planning explanations."
        elif any(term in lowered for term in ("detail", "explain", "evidence", "why", "more context")):
            after = "detailed"
            reason = "Operator requested more evidence and planning context."
        elif rating <= 2:
            after = "detailed"
            reason = "Low rating triggered more explicit evidence and rationale."
        else:
            after = before
            reason = "Feedback was stored; no safe behaviour rule was triggered."
        with self._lock:
            session = self._long_term.setdefault("sessions", {}).setdefault(session_id, {})
            session["response_style"] = after
            feedback = session.setdefault("feedback", [])
            feedback.append({"workflow_id": workflow_id, "rating": rating, "comment": comment,
                             "timestamp": now_iso(), "style_before": before, "style_after": after})
            session["feedback"] = feedback[-FEEDBACK_LIMIT:]
            self._save()
        return {"before": before, "after": after, "explanation": reason}

    def snapshot(self, session_id: str) -> dict[str, Any]:
        long_term = self._long_term.get("sessions", {}).get(session_id, {})
        return {"session_id": session_id, "short_term_turns": self.history(session_id),
                "response_style": self.preference(session_id),
                "feedback_count": len(long_term.get("feedback", [])),
                "retention": {"short_term_limit": SHORT_TERM_LIMIT, "short_term_ttl_minutes": 30,
                              "long_term": "Retained until full reset; feedback capped at 100 records."}}

    def reset(self, session_id: str, scope: str = "short") -> None:
        self._turns.pop(session_id, None)
        if scope == "all":
            with self._lock:
                self._long_term.get("sessions", {}).pop(session_id, None)
                self._save()
