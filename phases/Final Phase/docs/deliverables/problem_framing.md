# Problem framing

NOC engineers currently monitor telemetry, diagnose faults, design changes, execute them, and validate recovery across several tools. Sequential human handling increases mean time to restore and creates inconsistent evidence trails.

The Telecom AI Agent Framework automates this workflow with Diagnostic, Planning, Execution, and Validation Agents coordinated by an Orchestrator. MCP stores shared workflow context and ACP carries direct typed messages. Inputs are service telemetry and approved action templates. Outputs are anomalies, plans, execution records, validation results, protocol messages, latency, and event history.

Success targets are ≥95% detection recall, ≥90% plan validity, ≥90% simulated remediation success, complete traceability, and zero non-allow-listed actions. Expected failures include missing telemetry, unknown services, unsupported anomalies, invalid plans, execution errors, stale context, duplicate messages, and unsuccessful validation.

The POC uses an isolated network twin. It demonstrates autonomous behavior without contacting production equipment. Production adoption requires authenticated vendor adapters, durable state, canary rollout, rollback validation, and formal operational governance.
