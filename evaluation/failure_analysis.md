# Failure analysis

| Failure | Root cause | Current handling | Next improvement |
|---|---|---|---|
| Unknown service | Inventory has no matching twin | Bounded `FAILED` workflow and error event | Inventory discovery adapter |
| Unsupported anomaly | No approved plan template | Planning failure; no execution | Reviewed template registry |
| Blocked action | Plan requests action outside allow-list | Execution raises `PermissionError` | Signed policy bundles |
| Validation failure | Post-change metric still breaches threshold | Workflow ends `FAILED` | Automatic rollback and alternate plan |
| ACP recipient missing | Agent not registered | Message rejected and recorded as workflow error | Discovery health and retry policy |
| MCP state loss | In-memory context restarts | POC state is lost | Durable versioned context store |
| OpenAI API unavailable | Provider, network, quota, or credential failure | Retrieval degrades to labelled keyword fallback; live evaluation exits if provider verification fails | Provider monitoring, retry budget, and embedding cache |
