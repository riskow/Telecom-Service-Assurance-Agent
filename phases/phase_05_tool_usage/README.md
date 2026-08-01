# Phase 5 — MCP, ACP, and guarded tools

This phase defines telemetry lookup and simulated configuration as explicit tools. MCP stores shared headers, metadata, and payload. ACP routes typed messages between registered agents.

Routing selects telemetry tools for diagnosis and configuration tools only for validated plan steps. Unknown tools, unknown recipients, non-allow-listed actions, repeated messages, and excessive loops are rejected. The included demo shows both correct routing and a blocked action.
