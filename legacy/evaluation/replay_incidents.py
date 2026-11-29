"""Evaluate ResolveAI on saved incident snapshots without starting services."""
import argparse
import json
import os
from pathlib import Path
import re
import sys

from dotenv import load_dotenv
from groq import AuthenticationError, Groq, GroqError

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from legacy.agent import DEFAULT_MODEL, diagnose

CASES = json.loads(Path(__file__).with_name("incident_replays.json").read_text())


def score(case, trace):
    diagnosis = trace.get("diagnosis")
    if diagnosis is None:
        return {"completed": False, "category_match": False, "cause_match": False,
                "evidence_match": False}
    category_match = diagnosis["category"] == case["category"]
    # For ambiguous incidents, explicitly reporting an unknown cause is the expected result.
    cause_match = category_match and (
        case["category"] == "unknown"
        or bool(re.search(case["cause_pattern"], diagnosis["summary"], re.I))
    )
    evidence_claim = " ".join(diagnosis["evidence"])
    evidence_match = bool(re.search(case["evidence_pattern"], evidence_claim, re.I)) and any(
        call["endpoint"] == case["source"] and call["result"] == case["observations"][case["source"]]
        for call in trace["tool_calls"]
    )
    return {"completed": True, "category_match": category_match, "cause_match": cause_match,
            "evidence_match": evidence_match}


def read_snapshot(case, endpoint):
    return case["observations"].get(endpoint, {
        "http_status": 503, "body": {"error": "Diagnostic unavailable in this snapshot"},
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", nargs="+", choices=("v2", "v3", "v4"), default=["v3", "v4"])
    parser.add_argument("--case", action="append", choices=CASES)
    parser.add_argument("--rag", action="store_true", help="Add cited guidance from local runbooks")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    load_dotenv()
    if not os.getenv("GROQ_API_KEY", "").strip():
        parser.exit(1, "Set GROQ_API_KEY before running the incident replay.\n")
    try:
        args.output.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.exit(1, f"Output already exists at {args.output}. Choose a new --output path.\n")
    client = Groq(timeout=30, max_retries=0)
    model = os.getenv("GROQ_MODEL") or DEFAULT_MODEL
    report = {}
    for version in dict.fromkeys(args.version):
        rows = []
        report[version] = rows
        for case_id in dict.fromkeys(args.case or CASES):
            case = CASES[case_id]
            trace = {"version": version, "case": case_id, "model": model,
                     "alert": case["alert"], "tool_calls": []}
            try:
                trace["diagnosis"] = diagnose(
                    client, model, case["alert"], trace, verify=version != "v2",
                    deep=version == "v4", rag=args.rag,
                    reader=lambda endpoint: read_snapshot(case, endpoint),
                )
            except (GroqError, ValueError) as error:
                trace["error"] = type(error).__name__
            metrics = score(case, trace)
            path = args.output / f"{version}-{case_id}.json"
            path.write_text(json.dumps(trace, indent=2) + "\n")
            rows.append({"case": case_id, "family": case["family"], **metrics,
                         "error": trace.get("error"), "trace": path.name,
                         **({"runbook_rag": trace.get("runbook_rag")} if args.rag else {}),})
            (args.output / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
            if trace.get("error") == AuthenticationError.__name__:
                parser.exit(1, "Groq rejected GROQ_API_KEY. Load an active key and retry with a new --output path.\n")
            print(version, case_id, trace.get("error") or metrics, flush=True)
        print(f"{version}: {sum(row['completed'] for row in rows)}/{len(rows)} completed, "
              f"{sum(row['cause_match'] for row in rows)}/{len(rows)} cause matches, "
              f"{sum(row['evidence_match'] for row in rows)}/{len(rows)} evidence matches", flush=True)


if __name__ == "__main__":
    main()
