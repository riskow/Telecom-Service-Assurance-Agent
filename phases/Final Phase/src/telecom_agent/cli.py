"""CLI entry point for autonomous resolution workflows."""
from telecom_agent.orchestrator import Orchestrator


def main() -> None:
    framework = Orchestrator()
    print("Telecom AI Agent Framework (simulated network). Type a service ID or exit.")
    while True:
        service_id = input("Service: ").strip().upper()
        if service_id.lower() in {"exit", "quit"}:
            break
        print(framework.resolve(service_id).model_dump_json(indent=2))


if __name__ == "__main__":
    main()
