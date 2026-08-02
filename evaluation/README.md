# Evaluation

This folder contains the current engineering evaluation evidence for the integrated Telecom Service Assurance Agent.

## Live evaluation

From the repository root:

```powershell
.\.venv\Scripts\python.exe "evaluation\run_evaluation.py"
```

The harness loads `OPENAI_API_KEY` from `phases/Final Phase/.env`, verifies the official OpenAI embeddings endpoint with `text-embedding-3-small`, and then evaluates four workflow scenarios. It does not use a custom API base URL.

## Evidence

- `latest_results.json`: live provider verification, workflow quality, safety, tracing, retrieval method, and latency.
- `live_prompt_comparison_results.json`: complete live outputs for three prompt variants against the same three tests.
- `prompt_comparison.md`: readable Prompt -> Output -> Improved/Worsened comparison table.
- `evaluation_dataset.json`: five business and safety evaluation inputs.
- `failure_analysis.md`: anticipated failures, causes, controls, and next improvements.

## Offline fallback test

```powershell
.\.venv\Scripts\python.exe "evaluation\run_evaluation.py" --offline
```

Offline mode deliberately removes the API key for that process and tests the labelled keyword-retrieval fallback. It overwrites `latest_results.json`, so rerun the live command before submitting live evidence.
