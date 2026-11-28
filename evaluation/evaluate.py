"""Run and score the same NST artwork scenarios for V2 and V3."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "artwork_ground_truth.json").read_text())
LOGS_MISSING = r"logs?.{0,80}(unavailable|missing|inaccessible)|503.{0,80}logs?"


def score(case, trace):
    """Score category and cause cues, and flag what still needs human review."""
    diagnosis = trace.get("diagnosis")
    if not diagnosis or trace.get("error"):
        return {"completed": False, "category_match": False, "cause_match": False,
                "evidence_signal_match": False}

    expected = CASES[case]
    category_match = diagnosis["category"] == expected.get("expected_category", "application_error")
    citations = " ".join(diagnosis["evidence"])
    logs = [call["result"] for call in trace.get("tool_calls", [])
            if call["name"] == "get_recent_logs"]
    if case == "insufficient-evidence":
        cause_match = category_match
        evidence_match = bool(re.search(LOGS_MISSING, citations, re.I)) and any(
            log.get("http_status") == 503 for log in logs
        )
    else:
        cause_match = category_match and bool(re.search(
            expected["cause_pattern"], diagnosis["summary"], re.I
        ))
        evidence_pattern = expected.get("evidence_pattern", expected["cause_pattern"])
        evidence_match = bool(re.search(evidence_pattern, citations, re.I)) and any(
            expected["expected_log"].casefold() in str(log).casefold() for log in logs
        )
    return {"completed": True, "category_match": category_match, "cause_match": cause_match,
            "evidence_signal_match": evidence_match}


def evaluate(args):
    if not os.getenv("GROQ_API_KEY", "").strip():
        raise SystemExit("Set GROQ_API_KEY in this Terminal before running the evaluation.")
    if args.resume_from and not args.resume_from.is_dir():
        raise SystemExit(f"Previous evaluation directory does not exist: {args.resume_from}")
    args.output.mkdir(parents=True, exist_ok=False)
    cases = args.case or list(CASES)
    report = {"started_at": datetime.now(timezone.utc).isoformat(), "versions": {}}
    for version in args.version:
        results = []
        for case in cases:
            trace_path = args.output.resolve() / f"{version}-{case}.json"
            previous = args.resume_from / trace_path.name if args.resume_from else None
            trace = json.loads(previous.read_text()) if previous and previous.is_file() else {}
            reused = (
                trace.get("version") == version
                and trace.get("evaluation", {}).get("case") == case
                and trace.get("model") == (os.getenv("GROQ_MODEL") or "openai/gpt-oss-20b")
                and score(case, trace)["completed"]
            )
            if reused:
                shutil.copyfile(previous, trace_path)
                exit_code = 0
            else:
                completed = subprocess.run([
                    sys.executable, str(HERE / "run_artwork_case.py"), case,
                    "--version", version, "--port", str(args.port), "--output", str(trace_path),
                ], check=False)
                exit_code = completed.returncode
                trace = json.loads(trace_path.read_text()) if trace_path.exists() else {}
            results.append({
                "case": case, "family": CASES[case]["family"],
                "exit_code": exit_code, "reused_trace": reused,
                "run_error": trace.get("error") or ("Case runner failed" if exit_code else None),
                "trace": trace_path.name if trace else None,
                **score(case, trace),
                "action_for_review": (trace.get("diagnosis") or {}).get("recommended_action"),
                "action_rubric": CASES[case]["useful_action"],
            })
            families = {}
            for row in results:
                family = families.setdefault(row["family"], {"attempted": 0, "cause_match": 0})
                family["attempted"] += 1
                family["cause_match"] += row["cause_match"]
            report["versions"][version] = {
                "attempted": len(results),
                **{key: sum(row[key] for row in results) for key in (
                    "completed", "category_match", "cause_match", "evidence_signal_match"
                )},
                "families": families,
                "cases": results,
            }
            (args.output / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
    for version, results in report["versions"].items():
        print(f"{version}: {results['completed']}/{results['attempted']} completed, "
              f"{results['cause_match']}/{results['completed']} completed diagnoses matched the cause, "
              f"{results['cause_match']}/{results['attempted']} end-to-end cause matches, "
              f"{results['evidence_signal_match']}/{results['attempted']} evidence signal matches.")
    print(f"Evaluation saved to {args.output.resolve() / 'summary.json'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", nargs="+", choices=("v1", "v2", "v3"), default=["v2", "v3"])
    parser.add_argument("--case", action="append", choices=CASES)
    parser.add_argument("--port", type=int, default=5003)
    parser.add_argument("--resume-from", type=Path, help="Reuse completed traces from a prior batch")
    parser.add_argument("--output", type=Path, required=True, help="New directory for the evaluation")
    evaluate(parser.parse_args())
