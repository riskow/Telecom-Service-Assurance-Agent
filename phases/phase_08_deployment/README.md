# Phase 8 — Cloud-native deployment readiness

The framework follows 12-factor configuration, writes structured workflow events, captures latency and errors, and returns bounded `FAILED` results rather than crashing. Docker Compose runs MCP/orchestration on 8000, ACP/WebSocket on 8002, and the dashboard on 8080.

The POC assumes a single simulated network twin and in-process persistence. Production deployment requires durable MCP storage, authenticated ACP, secrets management, distributed tracing, and vendor-specific network adapters.
