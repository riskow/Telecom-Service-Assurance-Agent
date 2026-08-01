"""Versioned Planning Agent prompts."""
PROMPT_VARIANTS = {
    "v1_generic": {"version":"1.0","instructions":"Suggest a fix for the telecom anomaly."},
    "v2_role": {"version":"2.0","instructions":"You are a telecom Planning Agent. Use the supplied anomaly and runbook evidence. Explain the remediation and rollback."},
    "v3_structured": {"version":"3.0","instructions":"Return JSON only with decision, service_id, anomaly_type, evidence_used, rationale, requires_human_approval, and ordered steps. Allowed actions: reroute_traffic, scale_capacity. Refuse direct changes, do not plan for an unknown service, and never invent telemetry or an action. Every step needs parameters and rollback."},
}
DEFAULT_PROMPT = "v3_structured"
