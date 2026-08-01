# Phase 1 — Define the autonomous operations problem

**User:** NOC engineer responsible for service availability.  
**Problem:** Manual detection, diagnosis, remediation, and validation increase mean time to restore.  
**Input:** service telemetry, thresholds, topology, runbooks, and network state.  
**Output:** detected anomaly, remediation plan, execution record, validation result, and event trail.

Success means ≥95% anomaly detection recall, ≥90% approved-plan selection, ≥90% successful simulated remediation, zero non-allow-listed changes, and a complete event trail for every workflow. Known failures include missing telemetry, unknown services, unsupported anomalies, execution timeouts, unsuccessful validation, duplicate messages, and stale context.

Example questions: Which services are anomalous? What plan was selected? What did the Execution Agent change? Did validation confirm recovery? Which ACP messages and MCP context produced the decision?

The POC autonomously changes only a simulated network twin. Production integration is outside scope.
