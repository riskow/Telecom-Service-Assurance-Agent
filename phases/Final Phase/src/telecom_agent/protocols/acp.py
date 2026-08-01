"""In-process Agent Communication Protocol broker."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any, Callable


class ACPBroker:
    def __init__(self) -> None:
        self._handlers: dict[str, Callable[[dict[str, Any]], Any]] = {}
        self.messages: list[dict[str, Any]] = []

    def register(self, agent_id: str, handler: Callable[[dict[str, Any]], Any]) -> None:
        self._handlers[agent_id] = handler

    def send(self, sender: str, recipient: str, message_type: str, payload: dict[str, Any]) -> Any:
        message = {"sender": sender, "recipient": recipient, "type": message_type, "payload": payload,
                   "timestamp": datetime.now(timezone.utc).isoformat()}
        self.messages.append(message)
        if recipient not in self._handlers:
            raise LookupError(f"ACP recipient is not registered: {recipient}")
        return self._handlers[recipient](message)
