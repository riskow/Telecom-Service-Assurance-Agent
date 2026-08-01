# Phase 6 — Orchestration, planning, and context

The Orchestrator decomposes work into Detect → Plan → Execute → Validate. MCP provides workflow-scoped short-term context; completed workflow summaries form bounded long-term operational memory. Context expires after completion and can be reset. ACP messages retain correlation IDs so multi-turn investigations refer to the correct workflow.

The demo shows that later steps use the anomaly and plan produced earlier rather than asking the operator to repeat context.
