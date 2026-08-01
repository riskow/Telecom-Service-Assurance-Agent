# Safety and ethics review

Autonomous remediation can create customer impact if telemetry, plans, or validation are wrong. The POC therefore operates only on an isolated network twin, restricts execution to two allow-listed actions, preserves before/after evidence, and stops on unknown data or unsupported actions.

Production controls must include least-privilege identities, signed plans, authenticated MCP/ACP traffic, canary scope, rate limits, blast-radius limits, verified rollback, immutable audit logs, bias checks across regions and service tiers, and an emergency stop. Autonomous operation does not remove organizational accountability for policy, templates, and infrastructure access.
