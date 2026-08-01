"""Minimal Model Context Protocol store for shared workflow context."""
from __future__ import annotations
from copy import deepcopy
from typing import Any


class MCPContextStore:
    def __init__(self) -> None:
        self._contexts: dict[str, dict[str, Any]] = {}

    def create(self, workflow_id: str, headers: dict[str, str]) -> None:
        self._contexts[workflow_id] = {"headers": dict(headers), "metadata": {}, "payload": {}}

    def put(self, workflow_id: str, key: str, value: Any) -> None:
        self._contexts[workflow_id]["payload"][key] = deepcopy(value)

    def get(self, workflow_id: str, key: str, default: Any = None) -> Any:
        return deepcopy(self._contexts[workflow_id]["payload"].get(key, default))

    def snapshot(self, workflow_id: str) -> dict[str, Any]:
        return deepcopy(self._contexts[workflow_id])
