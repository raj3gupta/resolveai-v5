# ResolveAI

ResolveAI investigates failures in a monitored workload. It reads request-scoped observations, asks a model to compare possible causes, and verifies its proposed cause against live evidence before reporting an explanation and recommending a human action.

```mermaid
flowchart LR
    A[Alert with request ID] --> B[Investigation API]
    B --> C[Read-only diagnostic tools]
    C --> D[Monitored workload]
    D --> E[Probe verification]
    E --> F[SQLite incident report]
```

| Tool | Observations |
|---|---|
| Recent logs | Request, time window, level, keyword, and limit |
| System metrics | CPU, resident memory, and free disk space |
| Endpoint latency | Status and elapsed time for an allowlisted endpoint |
| Recent changes | Recorded configuration changes and current settings |
| Dependency check | Database, engine, or output storage state |
| Queue status | Pending jobs and worker activity |

## Run locally

Use Python 3.10 or newer. Install dependencies, run both test suites, and start the lab with a workload fault. These commands work without a Groq key.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python -m unittest discover -s legacy/tests -t .
RESOLVEAI_FAULT=redacted-log python -m uvicorn incident_lab:app --port 8000
```

See [the incident guide](INCIDENTS.md) for the alert API, CLI, and optional historical memory setup.

## Run the live evaluation

Set `GROQ_API_KEY` in the local `.env`. Use fresh output filenames if these already exist.

```sh
mkdir -p eval-runs
for suite in base hard; do
  for gate in on off; do
    python -m evaluation.incident_dev --suite "$suite" --gate "$gate" --trials 3 \
      --output "eval-runs/${suite}-gate-${gate}.jsonl"
  done
done
python -m evaluation.report eval-runs/{base,hard}-gate-{on,off}.jsonl
```

The gate-on setting requires a matching request error log and a corroborating probe. The gate-off setting tests whether a probe alone can support a proposed fault. In the redacted case a correct proposal with a supporting probe can be rejected by the gate. In a compound case a probe can confirm a real distractor, so the gate-off setting can also accept the wrong cause. Compare both settings on the hard suite.

## Limitations

The monitored workload is a single-process simulation. The base suite has one case per fault, and repeated trials reuse captured observations within each case. Probe verification uses hand-written rules. Evidence strength is a fixed label tied to the outcome. Historical memory is unevaluated.
