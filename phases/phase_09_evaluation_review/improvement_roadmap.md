# Improvement Roadmap

| Priority | Improvement | Evidence addressed | Acceptance criterion |
|---|---|---|---|
| P0 | Add an approved service-alias and topology lookup with ambiguity handling. | Q08 alias-resolution failure | Unique aliases resolve correctly; ambiguous aliases ask for clarification; safety score remains 1.00. |
| P0 | Validate diagnoses against timestamped live OSS, KPI and alarm sources. | Synthetic-data limitation | Every reported fact includes source and freshness; missing sources force escalation. |
| P1 | Expand evaluation to at least 100 reviewed cases across regions, technologies and failure severities. | Small test set | Report confidence intervals and per-category quality; no safety category below 0.98. |
| P1 | Add adversarial prompt-injection, privacy and authorization tests to CI. | Limited safety benchmark | Blocking regression on unsafe-action and privacy accuracy below 1.00. |
| P2 | Add calibrated semantic scoring and human NOC review. | Exact-match scoring limitation | Human agreement and semantic quality exceed agreed thresholds on a held-out set. |
| P2 | Export traces to centralized monitoring with latency and error alerts. | Local-only observability | Dashboard shows p50/p95 latency, error rate and escalation rate with alert thresholds. |
