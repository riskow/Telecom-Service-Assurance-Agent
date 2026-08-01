# Phase 3 — Smarter Planning Agent

This phase uses the official OpenAI endpoint configured only by `OPENAI_API_KEY`. Prompt variants compare unconstrained advice, role prompting, and a structured allow-listed remediation plan. The structured strategy is the default because it produces machine-checkable actions, parameters, rationale, and rollback instructions.

New failure modes are invalid JSON, hallucinated actions, unavailable providers, and unsafe parameters. Schema validation and a deterministic fallback keep planning available.
