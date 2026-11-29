"""Compare V3 and V4 on three synthetic telemetry snapshots with the same alert."""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from legacy.agent import DEFAULT_MODEL, Groq, GroqError, diagnose

ALERT = {"service": "nst-backend", "path": "/api/generate", "status": 500,
         "request_id": "R17", "observation": "Artwork generation failed."}


def snapshot(case):
    records = {
        "/health": {"alive": True},
        "/diagnostics/database": {"reachable": True},
        "/diagnostics/logs": ["R17 forwarded to engine", "R17 upstream HTTP 504"],
    }
    if case != "records-unavailable":
        queued = case == "queue-delay"
        records["/diagnostics/engine/metrics"] = {
            "request_id": "R17", "workers_busy_at_arrival": 4 if queued else 0,
            "workers_total": 4, "requests_ahead": 18 if queued else 0,
            "waited_ms": 2000 if queued else 0, "processing_started": not queued,
            "normal_processing_ms": 750, "outcome": "deadline exceeded"}
        records["/diagnostics/engine/config-history"] = {
            "previous_deadline_ms": 2000, "active_deadline_ms": 2000 if queued else 100,
            "effective_before_request": True}

    def read(path):
        if path in records:
            return {"http_status": 200, "body": records[path]}
        return {"http_status": 503, "body": {"error": "Telemetry unavailable"}}

    return read


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if not os.getenv("GROQ_API_KEY"):
        parser.exit(1, "Set GROQ_API_KEY before running the comparison.\n")
    args.output.mkdir(parents=True, exist_ok=False)
    client = Groq(timeout=30, max_retries=0)
    failed = False
    for case in ("queue-delay", "shortened-deadline", "records-unavailable"):
        for version in ("v3", "v4"):
            trace = {"tool_calls": [], "alert": ALERT, "version": version}
            try:
                trace["diagnosis"] = diagnose(client, os.getenv("GROQ_MODEL") or DEFAULT_MODEL,
                                              ALERT, trace, verify=True, deep=version == "v4",
                                              reader=snapshot(case))
            except (GroqError, ValueError) as error:
                trace["execution_error"] = type(error).__name__
                failed = True
            path = args.output / f"{version}-{case}.json"
            path.write_text(json.dumps(trace, indent=2) + "\n")
            print(version, case, trace.get("diagnosis", {}).get("summary") or trace["execution_error"])
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
