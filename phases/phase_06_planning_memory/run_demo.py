"""Phase 6 orchestration and workflow-context demonstration."""
from telecom_agent.orchestrator import Orchestrator

if __name__ == "__main__":
    framework = Orchestrator()
    result = framework.resolve("ENT-5G-001")
    print("State:", result.state.value)
    for event in result.events:
        print(f"{event.agent:18} {event.action:10} {event.status:10} {event.detail}")
    print("MCP keys:", list(framework.mcp.snapshot(result.workflow_id)["payload"]))
    print("ACP messages:", len(result.acp_messages))
