# Investigate a running workload

Run from the repository root in a Python 3.10+ environment.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m unittest discover -s legacy/tests -t . -v
```

Supply your Groq key via the ignored local .env file (copy .env.example if needed).

**1. Start the monitored workload.** This local items workload uses SQLite, a worker pool, and a local engine that answers probes over socket pairs. Set one RESOLVEAI_FAULT per process. Supported values are healthy, slow-upstream, upstream-down, db-unreachable, bad-config, readonly-output, high-cpu, memory-pressure, bad-deployment, queue-backlog, and expired-credentials. Restart the workload to change the fault. CPU load lasts until shutdown. Memory pressure allocates 48 MiB and triggers an application memory budget. The credentials case enforces a local expiry check.

```sh
RESOLVEAI_FAULT=bad-config python -m uvicorn incident_lab:app --port 8000
```

**2. Start the investigation API** in another terminal using the same Python environment.

```sh
python -m uvicorn incident_api:app --port 8001
```

**3. Trigger a request**, then investigate its request ID. Run in a third terminal.

```sh
curl -sS -X POST http://127.0.0.1:8000/work > alert.json
python agent.py alert.json --version incident --budget 8
curl -sS -X POST -H 'Content-Type: application/json' --data-binary @alert.json http://127.0.0.1:8001/alerts
```

Read the report using the incident ID returned by the last command.

```sh
curl -sS http://127.0.0.1:8001/incidents/INCIDENT_ID
```

Reports default to incidents.sqlite. Keep both services on loopback. Pending background work is process-local.

**4. Compare decisions on the same observations.** The development runner captures each workload once per invocation and evaluates limited diagnostic choices, all choices, and compact context against the same observations. Verification probes are available in every profile. The per-run JSONL includes the expected and reported causes, proposed cause before verification, correctness, tool count, reported Groq tokens, and investigation latency. Timing is for replay plus inference, excluding fault creation. Failed model calls are recorded as errors. Use a fresh output path each time.

```sh
python evaluation/incident_dev.py --output dev-results.jsonl
```

**5. Include historical memory** only with independently resolved operational records. Provide an operator-curated JSONL export using fields incident_id, symptoms, evidence, cause, fix, resolved (true), and split ("production"). Keep all synthetic development and test data out of this export. Provenance depends on the supplied labels. The lookup embeds records and query with the same local Ollama model, then uses cosine similarity. Start Ollama locally before running:

```sh
ollama pull nomic-embed-text
export RESOLVEAI_HISTORY=/absolute/path/to/resolved-production.jsonl
python evaluation/incident_dev.py --with-memory --output dev-memory-results.jsonl
python agent.py alert.json --version incident --rag
```

For the API, include "memory": true or "context": false in the POST /alerts JSON to switch either feature. For the CLI use --no-context to disable compaction.
