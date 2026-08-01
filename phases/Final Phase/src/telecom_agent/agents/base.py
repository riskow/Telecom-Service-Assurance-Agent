"""Lifecycle support shared by all specialized agents."""
from __future__ import annotations
from enum import Enum


class AgentState(str, Enum):
    CREATED = "CREATED"
    READY = "READY"
    BUSY = "BUSY"
    ERROR = "ERROR"
    STOPPED = "STOPPED"


class BaseAgent:
    def __init__(self, agent_id: str) -> None:
        self.agent_id = agent_id
        self.state = AgentState.CREATED

    def start(self) -> None:
        self.state = AgentState.READY

    def stop(self) -> None:
        self.state = AgentState.STOPPED

    def run_guarded(self, operation):
        if self.state == AgentState.CREATED:
            self.start()
        if self.state != AgentState.READY:
            raise RuntimeError(f"{self.agent_id} is not ready")
        self.state = AgentState.BUSY
        try:
            result = operation()
            self.state = AgentState.READY
            return result
        except Exception:
            self.state = AgentState.ERROR
            raise
