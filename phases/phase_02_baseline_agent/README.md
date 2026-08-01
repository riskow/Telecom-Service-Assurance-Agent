# Phase 2 — Basic Diagnostic Agent

`basic_agent.py` accepts service telemetry and applies transparent thresholds: packet loss above 2% or CPU above 85% creates an anomaly. `run_demo.py` logs healthy, packet-loss, and CPU-saturation samples.

Limitations: fixed thresholds do not capture seasonality, and this agent detects but cannot plan or resolve an issue. These limitations motivate specialized cooperating agents.
